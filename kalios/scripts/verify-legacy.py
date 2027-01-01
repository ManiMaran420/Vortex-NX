#!/usr/bin/env python3
"""Fail-closed legacy Mariko boot and module ABI gates. No hardware writes."""
import argparse
import configparser
import gzip
import hashlib
import json
import lzma
from pathlib import Path, PurePosixPath
import struct
import subprocess

RELEASE = "4.9.140-l4t+"
ASSETS = ("bl31.bin", "bl33.bin", "uImage", "nx-plat.dtimg", "boot.scr", "initramfs")
SHARED = {"l4t": "1", "id": "SWR-JAM", "rootfstype": "ext4", "emmc": "0",
          "r2p_action": "bootloader", "fbconsole": "0", "rootlabel_retries": "50",
          "ddr200_enable": "0", "bootargs_extra": "console=tty0 loglevel=8 ignore_loglevel"}

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def verify_boot(fat):
    fat = fat.resolve()
    result = {}
    for name in ("kali-console", "kali-native-v2"):
        ini = fat / "bootloader" / "ini" / (name + ".ini")
        if ini.is_symlink() or not ini.resolve().is_relative_to(fat):
            raise ValueError("Invalid launch profile path")
        cfg = configparser.ConfigParser(interpolation=None, strict=True)
        with ini.open(encoding="utf-8") as f:
            cfg.read_file(f)
        if cfg.defaults() or len(cfg.sections()) != 1:
            raise ValueError(f"{ini.name}: expected exactly one section")
        expected = SHARED | {"boot_prefixes": f"/switchroot/{name}/"}
        if dict(cfg[cfg.sections()[0]]) != expected:
            raise ValueError(f"{ini.name}: boot settings differ from verified legacy profile")
        result[name] = {}
        for asset in ASSETS:
            f = fat / "switchroot" / name / asset
            if not f.resolve().is_relative_to(fat) or not f.is_file() or f.is_symlink() or f.stat().st_size == 0:
                raise ValueError(f"Missing/invalid boot asset: {name}/{asset}")
            result[name][asset] = digest(f)
    for asset in ASSETS[:-1]:
        if result["kali-console"][asset] != result["kali-native-v2"][asset]:
            raise ValueError(f"Primary/recovery boot component differs: {asset}")
    if result["kali-console"]["initramfs"] == result["kali-native-v2"]["initramfs"]:
        raise ValueError("Primary and recovery must retain separate initramfs")
    # The generated payload owns exactly two entries. Do not try to emulate
    # Hekate's parser or overlook FAT case variants. This checks staging only.
    active = {p.name for p in (fat / "bootloader/ini").iterdir()
              if p.name.casefold().endswith(".ini")}
    if active != {"kali-console.ini", "kali-native-v2.ini"}:
        raise ValueError(f"Unexpected launch profiles: {sorted(active)}")
    return {"profile": "legacy-mariko", "root_label": "SWR-JAM", "assets": result}

def safe_module(directory, name):
    rel = PurePosixPath(name)
    if rel.is_absolute() or ".." in rel.parts or not name.endswith((".ko", ".ko.gz", ".ko.xz", ".ko.zst")):
        raise ValueError(f"Invalid module dependency path: {name}")
    file = directory / name
    if not file.is_file() or not file.resolve().is_relative_to(directory):
        raise ValueError(f"Missing or escaped module: {name}")
    return file

def module_magic(path):
    return subprocess.check_output(["modinfo", "-F", "vermagic", str(path)], text=True).strip()

def module_arch(path):
    if path.name.endswith(".gz"):
        with gzip.open(path, "rb") as f: header = f.read(20)
    elif path.name.endswith(".xz"):
        with lzma.open(path, "rb") as f: header = f.read(20)
    elif path.name.endswith(".zst"):
        # Read only the header, then stop decompression.
        with subprocess.Popen(["zstd", "-dc", "--", str(path)], stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL) as proc:
            header = proc.stdout.read(20)
            proc.terminate()
    else:
        with path.open("rb") as f: header = f.read(20)
    return len(header) == 20 and header[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<HH", header, 16) == (1, 183)

def verify_modules(root, release, magic=module_magic, arch=module_arch):
    if release != RELEASE:
        raise ValueError("Wrong legacy kernel release")
    root = root.resolve()
    directory = (root / "lib/modules" / release).resolve()
    if not directory.is_relative_to(root) or not directory.is_dir():
        raise ValueError("Missing or escaped modules directory")
    dep = directory / "modules.dep"
    if dep.is_symlink() or not dep.is_file():
        raise ValueError("Missing or linked module index")
    modules = {}
    for line in dep.read_text().splitlines():
        if not line.strip(): continue
        name, sep, deps = line.partition(":")
        if not sep or name in modules:
            raise ValueError("Malformed/duplicate modules.dep entry")
        path = safe_module(directory, name)
        for dependency in deps.split():
            safe_module(directory, dependency)
        modules[name] = path
    if not modules:
        raise ValueError("No kernel modules in modules.dep")
    actual = {p.relative_to(directory).as_posix() for p in directory.rglob("*")
              if p.is_file() and p.name.endswith((".ko", ".ko.gz", ".ko.xz", ".ko.zst"))}
    if set(modules) != actual:
        raise ValueError(f"Module index mismatch: unindexed={sorted(actual-set(modules))[:10]}, missing={sorted(set(modules)-actual)[:10]}")
    for name, path in modules.items():
        vermagic = magic(path).split()
        if not vermagic or vermagic[0] != release:
            raise ValueError(f"Kernel vermagic mismatch: {name}")
        if not arch(path):
            raise ValueError(f"Not an ARM64 ELF module: {name}")
    return {"kernel_release": release, "verified_module_count": len(modules),
            "note": "Build-time architecture and vermagic checks; driver binding not established"}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    b = sub.add_parser("boot"); b.add_argument("fat", type=Path)
    m = sub.add_parser("modules"); m.add_argument("root", type=Path); m.add_argument("release")
    a = p.parse_args()
    try:
        result = verify_boot(a.fat) if a.action == "boot" else verify_modules(a.root, a.release)
    except (ValueError, OSError, configparser.Error, subprocess.SubprocessError) as err:
        p.exit(1, f"Legacy contract failed: {err}\n")
    print(json.dumps(result, indent=2, sort_keys=True))

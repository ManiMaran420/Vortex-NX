#!/usr/bin/env python3
"""Stage narrowly selected Switchroot userspace inputs in a disposable Kali tree.
No vendor maintainer scripts, generic loader overrides, power/dock rules or global apt changes.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import struct

VENDOR_RE = re.compile(r"(?:libnv[a-zA-Z0-9_-]*|lib(?:EGL|GLESv1_CM|GLESv2|GLX)_nvidia|libdrm_nvdc|libffi)\.so(?:\.[0-9.]+)?$")
REQUIRED = ("libEGL_nvidia.so.0", "libGLESv2_nvidia.so.2", "libnvrm.so",
            "libnvidia-eglcore.so.32.3.1", "libnvgbm.so", "libffi.so.6")
LIBS = {"nvidia-l4t-core": ("usr/lib/aarch64-linux-gnu/tegra", "usr/lib/aarch64-linux-gnu"),
        "nvidia-l4t-3d-core": ("usr/lib/aarch64-linux-gnu/tegra", "usr/lib/aarch64-linux-gnu/tegra-egl"),
        "nvidia-l4t-wayland": ("usr/lib/aarch64-linux-gnu/tegra",),
        "libffi6": ("usr/lib/aarch64-linux-gnu",)}

def sha(path):
    with path.open("rb") as f: return hashlib.file_digest(f, "sha256").hexdigest()

def resolved(path, base):
    # Package trees may contain absolute symlinks; never follow them into host.
    p = path
    for _ in range(32):
        if not p.is_relative_to(base):
            raise ValueError(f"Package path escape: {path}")
        if not p.is_symlink():
            if not p.is_file() or not p.resolve().is_relative_to(base):
                raise ValueError(f"Missing/escaped package file: {path}")
            return p
        target = Path(os.readlink(p))
        p = Path(os.path.normpath(base / str(target).lstrip("/") if target.is_absolute() else p.parent / target))
    raise ValueError(f"Package symlink loop: {path}")

def elf(path, kind):
    with path.open("rb") as f: h = f.read(20)
    if len(h) != 20 or h[:6] != b"\x7fELF\x02\x01" or struct.unpack_from("<H", h, 18)[0] != 183 or struct.unpack_from("<H", h, 16)[0] not in kind:
        raise ValueError(f"Unexpected non-ARM64 ELF: {path.name}")

def safe_write(src, dst, root, mode):
    if not dst.parent.resolve().is_relative_to(root):
        raise ValueError(f"Target parent escaped root: {dst}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        if dst.is_file() and not dst.is_symlink() and sha(dst) == sha(src):
            return
        raise ValueError(f"Conflicting staged file: {dst.name}")
    shutil.copyfile(src, dst)
    dst.chmod(mode)

def stage(extracted, root):
    root, extracted = root.resolve(), extracted.resolve()
    target = root / "opt/vortex/tegra"
    if target.exists() or target.is_symlink():
        raise ValueError("Refusing to overwrite an existing vendor prefix")
    files = []
    for package, directories in LIBS.items():
        base = extracted / package
        for directory in directories:
            source = base / directory
            if not source.is_dir(): continue
            for entry in sorted(source.iterdir()):
                if not VENDOR_RE.fullmatch(entry.name): continue
                actual = resolved(entry, base)
                elf(actual, (3,))
                dst = target / "lib" / entry.name
                safe_write(actual, dst, root, 0o644)
                files.append({"package":package,"path":str(dst.relative_to(root)),"sha256":sha(dst)})
    for name in REQUIRED:
        if not (target / "lib" / name).is_file():
            raise ValueError(f"Required vendor library absent: {name}")
    # Preserve vendor and compatibility-library notices in the private prefix.
    for package in (*LIBS, "joycond", "switch-alsa-ucm2"):
        base = extracted / package
        for docdir in (base / "usr/share/doc" / package, base / "usr/share/doc/nvidia-tegra"):
            if not docdir.is_dir(): continue
            for doc in sorted(docdir.iterdir()):
                if doc.name == "copyright" or doc.name.startswith(("LICENSE", "L4T_End_User_License")):
                    safe_write(resolved(doc,base),target/"licenses"/docdir.name/doc.name,root,0o644)
    # Generated scoped GLVND selector. Nothing installed into /etc/ld.so.conf.d
    # or global EGL/Vulkan search paths; the legacy libdrm alias is excluded.
    vendor = {"file_format_version":"1.0.0","ICD":{"library_path":"/opt/vortex/tegra/lib/libEGL_nvidia.so.0"}}
    (target / "egl-vendor.json").write_text(json.dumps(vendor, indent=2)+"\n")
    # Vendor joycond is opt-in; do not activate its systemd unit or upstream udev rules.
    base = extracted / "joycond"
    joy = resolved(base / "usr/bin/joycond", base)
    elf(joy, (2,3))
    dst = target / "bin/joycond"
    safe_write(joy,dst,root,0o755)
    files.append({"package":"joycond","path":str(dst.relative_to(root)),"sha256":sha(dst)})
    # Copy only board ALSA UCM data, not old WirePlumber Lua or global asound.conf.
    base = extracted / "switch-alsa-ucm2"
    source = base / "usr/share/alsa/ucm2"
    audio = []
    for entry in sorted(source.rglob("*")):
        if entry.is_dir() and not entry.is_symlink(): continue
        rel = entry.relative_to(source)
        if rel.suffix != ".conf" or rel.parts[0] not in ("Tegra","conf.d"):
            raise ValueError(f"Unexpected UCM path: {rel}")
        actual = resolved(entry,base)
        if not actual.is_relative_to(source):
            raise ValueError(f"UCM symlink escape: {rel}")
        # Preserve relative links where possible, and never replace Kali's existing data.
        dst = root / "usr/share/alsa/ucm2" / rel
        if not dst.parent.resolve().is_relative_to(root): raise ValueError("UCM target escape")
        dst.parent.mkdir(parents=True,exist_ok=True)
        if dst.exists() or dst.is_symlink():
            status = "already-present-identical" if dst.is_file() and dst.resolve().is_relative_to(root) and sha(dst)==sha(actual) else "native-conflict-retained"
        elif entry.is_symlink():
            link = os.path.relpath(root/"usr/share/alsa/ucm2"/actual.relative_to(source),dst.parent)
            dst.symlink_to(link)
            status = "installed-link"
        else:
            safe_write(actual,dst,root,0o644)
            status = "installed"
        audio.append({"path":str(rel),"status":status,"sha256":sha(actual)})
    if not audio: raise ValueError("No board UCM data")
    return {"vendor_release":"32.3.1-20191209225816","files":files,"audio":audio,
            "graphics":"isolated preinstalled userspace; no global library overrides; runtime EGL/GBM unverified",
            "not_installed":["vendor init/config scripts", "legacy libdrm.so.2 alias", "dock/power/sudo rules",
                             "obsolete WirePlumber Lua", "global Vulkan layer", "vendor multimedia/CUDA"],
            "joycond":"preinstalled, manual enable only"}

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("extracted",type=Path);p.add_argument("root",type=Path)
    a=p.parse_args()
    print(json.dumps(stage(a.extracted,a.root),indent=2,sort_keys=True))

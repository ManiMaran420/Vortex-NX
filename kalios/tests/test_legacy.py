import runpy
import tempfile
import unittest
from pathlib import Path
C = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/verify-legacy.py"))
class LegacyContract(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
    def tearDown(self):
        self.temp.cleanup()
    def boot(self):
        for name in ("kali-console", "kali-native-v2"):
            prefix = self.root / "switchroot" / name
            prefix.mkdir(parents=True)
            ini = self.root / "bootloader/ini" / (name + ".ini")
            ini.parent.mkdir(parents=True, exist_ok=True)
            settings = C["SHARED"] | {"boot_prefixes":f"/switchroot/{name}/"}
            ini.write_text("[Test]\n" + "\n".join(f"{k}={v}" for k,v in settings.items()))
            for asset in C["ASSETS"]:
                (prefix / asset).write_bytes((asset if asset != "initramfs" else name).encode())
    def test_boot(self):
        self.boot()
        self.assertEqual(C["verify_boot"](self.root)["root_label"], "SWR-JAM")
        p = self.root / "bootloader/ini/kali-native-v2.ini"
        p.write_text(p.read_text().replace("emmc=0","emmc=1"))
        with self.assertRaises(ValueError): C["verify_boot"](self.root)
    def test_boot_mismatch(self):
        self.boot()
        (self.root / "switchroot/kali-native-v2/uImage").write_bytes(b"wrong")
        with self.assertRaises(ValueError): C["verify_boot"](self.root)
    def test_donor_entry(self):
        self.boot()
        (self.root / "bootloader/ini/Kali-Mariko.ini").touch()
        with self.assertRaises(ValueError): C["verify_boot"](self.root)
    def test_unreviewed_profiles(self):
        self.boot()
        for name in ("extra.ini", "extra.INI", "KALI-CONSOLE.Ini"):
            f = self.root / "bootloader/ini" / name
            f.write_text("[ALT]\nl4t=1\nemmc=1\n")
            with self.assertRaises(ValueError): C["verify_boot"](self.root)
            f.unlink()
    def test_linked_profile(self):
        self.boot()
        p = self.root / "bootloader/ini/kali-console.ini"
        p.rename(p.with_suffix(".disabled"))
        p.symlink_to("kali-console.disabled")
        with self.assertRaises(ValueError): C["verify_boot"](self.root)
    def test_modules(self):
        release = C["RELEASE"]
        directory = self.root / "lib/modules" / release
        directory.mkdir(parents=True)
        (directory / "a.ko").write_bytes(b"fixture")
        (directory / "modules.dep").write_text("a.ko:\n")
        good = lambda _: release + " SMP"
        self.assertEqual(C["verify_modules"](self.root, release, good, lambda _:True)["verified_module_count"], 1)
        with self.assertRaises(ValueError): C["verify_modules"](self.root, release, lambda _:"5.10", lambda _:True)
        with self.assertRaises(ValueError): C["verify_modules"](self.root, release, good, lambda _:False)
        (directory / "extra.ko").touch()
        with self.assertRaises(ValueError): C["verify_modules"](self.root, release, good, lambda _:True)
    def test_path_escape(self):
        d = self.root / "lib/modules" / C["RELEASE"]
        d.mkdir(parents=True)
        (d / "modules.dep").write_text("../outside.ko:\n")
        with self.assertRaises(ValueError): C["verify_modules"](self.root, C["RELEASE"])
if __name__ == "__main__":
    unittest.main()

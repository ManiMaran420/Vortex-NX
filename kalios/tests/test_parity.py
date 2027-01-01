import runpy, tempfile, unittest, struct
from pathlib import Path
M=runpy.run_path(str(Path(__file__).resolve().parents[1]/"scripts/stage-parity.py"))
class Stage(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.base=Path(self.temp.name)
        self.root=self.base/"root";self.root.mkdir();self.extract=self.base/"extracted";self.extract.mkdir()
    def tearDown(self): self.temp.cleanup()
    def fixture(self,name,folder,file):
        p=self.extract/name/folder/file; p.parent.mkdir(parents=True,exist_ok=True)
        h=bytearray(20);h[:6]=b"\x7fELF\x02\x01";struct.pack_into("<HH",h,16,3,183);p.write_bytes(h);return p
    def populate(self):
        for file in ("libnvrm.so","libnvgbm.so","libdrm.so.2"):
            self.fixture("nvidia-l4t-core","usr/lib/aarch64-linux-gnu/tegra",file)
        for file in ("libEGL_nvidia.so.0","libGLESv2_nvidia.so.2","libnvidia-eglcore.so.32.3.1"):
            self.fixture("nvidia-l4t-3d-core","usr/lib/aarch64-linux-gnu/tegra-egl",file)
        self.fixture("libffi6","usr/lib/aarch64-linux-gnu","libffi.so.6")
        self.fixture("joycond","usr/bin","joycond")
        u=self.extract/"switch-alsa-ucm2/usr/share/alsa/ucm2/Tegra/test.conf";u.parent.mkdir(parents=True);u.write_text("test")
    def test_isolation(self):
        self.populate();result=M["stage"](self.extract,self.root)
        self.assertTrue((self.root/"opt/vortex/tegra/lib/libEGL_nvidia.so.0").is_file())
        self.assertFalse((self.root/"opt/vortex/tegra/lib/libdrm.so.2").exists())
        self.assertFalse((self.root/"etc/ld.so.conf.d").exists())
        self.assertEqual(result["audio"][0]["status"],"installed")
    def test_missing_elf(self):
        self.populate();p=self.extract/"libffi6/usr/lib/aarch64-linux-gnu/libffi.so.6";p.write_bytes(b"bad")
        with self.assertRaises(ValueError):M["stage"](self.extract,self.root)
    def test_conflict(self):
        self.populate();p=self.root/"usr/share/alsa/ucm2/Tegra/test.conf";p.parent.mkdir(parents=True);p.write_text("native")
        result=M["stage"](self.extract,self.root)
        self.assertEqual(p.read_text(),"native");self.assertEqual(result["audio"][0]["status"],"native-conflict-retained")
if __name__=="__main__":unittest.main()

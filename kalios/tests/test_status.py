import json
import runpy
import tempfile
import unittest
from pathlib import Path

snapshot = runpy.run_path(str(Path(__file__).resolve().parents[1] / "files/vortex-status"))["snapshot"]

class Status(unittest.TestCase):
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            data = snapshot(Path(d), "fake")
            self.assertEqual(data["api_version"], 1)
            self.assertEqual(data["thermal"], [])
    def test_session(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d, patch.object(Path, "is_socket", lambda p: p.name == "io.systemd.Udev"):
            r = Path(d)
            (r/"run/udev").mkdir(parents=True)
            (r/"run/vortex").mkdir()
            self.assertFalse(snapshot(r)["session_checks"]["udev_ready"])
            (r/"run/vortex/udev.ready").touch()
            self.assertTrue(snapshot(r)["session_checks"]["udev_ready"])
            self.assertFalse(snapshot(r)["session_checks"]["dbus_socket"])
    def test_devices(self):
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            for path, value in {"sys/class/thermal/thermal_zone0/temp":"42000",
                 "sys/class/net/wlan0/operstate":"up",
                 "sys/class/net/wlan0/address":"SECRET",
                 "dev/dri/card0":""}.items():
                p = r / path
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(value)
            data = snapshot(r, "fake")
            self.assertEqual(data["thermal"][0]["millidegrees_c"], 42000)
            self.assertEqual(data["graphics"]["drm_cards"], ["card0"])
            self.assertNotIn("SECRET", json.dumps(data))

if __name__ == "__main__":
    unittest.main()

import runpy
import unittest
from pathlib import Path
render = runpy.run_path(str(Path(__file__).resolve().parents[1] / "files/vortex-status-ui"))["render"]
class StatusUI(unittest.TestCase):
    def test_empty(self):
        result = render({"api_version": 1})
        self.assertIn("No thermal readings", result)
        self.assertIn("No DRM cards detected", result)
    def test_session(self):
        result = render({"api_version":1,"session_checks":{"dbus_socket":True}})
        self.assertIn("D-Bus socket: detected",result)
        self.assertIn("udev readiness: unavailable",result)
    def test_data(self):
        result = render({"api_version":1, "kernel_release":"4.9", "thermal":[{"type":"cpu","millidegrees_c":42000}], "power":[{"name":"BAT0","capacity":"0","status":None}], "network":[{"interface":"wlan0","state":"up"}], "graphics":{"drm_cards":["card0"]}})
        for expected in ("42.0 °C", "0%", "Unavailable", "wlan0: up", "card0"):
            self.assertIn(expected, result)
    def test_unknown_version(self):
        with self.assertRaises(ValueError):
            render({"api_version":2})
if __name__ == "__main__":
    unittest.main()

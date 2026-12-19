from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import desktop


class DesktopServiceTests(unittest.TestCase):
    def test_running_game_is_rejected_before_any_writes(self):
        with tempfile.TemporaryDirectory() as temp:
            data = Path(temp) / "game"
            with patch.object(desktop.installer, "running", return_value=True):
                with self.assertRaisesRegex(ValueError, "Close ITGmania"):
                    desktop.Service().apply("install", data, data)
            self.assertFalse(data.exists())

    def test_overlay_failure_does_not_leave_a_running_service(self):
        service = desktop.Service()
        with patch.object(desktop.itg_paths, "resolve_layout", side_effect=ValueError("Missing preferences")):
            with self.assertRaisesRegex(ValueError, "Missing preferences"):
                service.start_overlay(Path("missing"), None)
        self.assertIsNone(service.server)
        service.stop_overlay()


if __name__ == "__main__":
    unittest.main()

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("installer", Path(__file__).parents[1] / "tools/install.py")
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallerTests(unittest.TestCase):
    def test_scoped_host_change_preserves_other_preferences(self):
        before = b"[Options]\r\nTheme=Simply Love\r\nHttpAllowHosts=*.groovestats.com,*.itgmania.com\r\nHttpEnabled=1\r\n[Game-dance]\r\nTheme=Simply Love\r\n"
        after, added = installer.update_hosts(before)
        self.assertTrue(added)
        self.assertEqual(after.replace(b",app.hyperate.io", b""), before)
        self.assertEqual(installer.update_hosts(after), (after, False))
        self.assertEqual(installer.update_hosts(after, remove=True)[0], before)

    def test_existing_wildcard_is_respected(self):
        before = b"[Options]\nHttpAllowHosts=*.hyperate.io,example.org\n"
        self.assertEqual(installer.update_hosts(before), (before, False))

    def test_missing_key_and_bom(self):
        before = b"\xef\xbb\xbf[Options]\r\nTheme=Simply Love\r\n"
        after, added = installer.update_hosts(before)
        self.assertTrue(added)
        self.assertTrue(after.startswith(b"\xef\xbb\xbf[Options]\r\nHttpAllowHosts="))
        self.assertIn(b"\r\nTheme=Simply Love\r\n", after)

    def test_missing_options_rejected(self):
        with self.assertRaises(ValueError):
            installer.update_hosts(b"[Unrelated]\nHttpAllowHosts=example.org\n")

    def fixture(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        data, app = root / "data", root / "ITGmania.app"
        (data / "Save").mkdir(parents=True)
        prefs = b"[Options]\nHttpAllowHosts=example.org\nTheme=Simply Love\n"
        (data / "Save/Preferences.ini").write_bytes(prefs)
        (data / "Save/HypeRate.json").write_text('{"id":"0012","x":0.3,"scale":0.8}')
        bundled = app / "Contents/Resources/Themes/Simply Love/Modules"
        bundled.mkdir(parents=True)
        (bundled / "README.md").write_text("Fixture")
        (bundled / "unrelated.lua").write_text("untouched")
        return data, app, prefs

    def test_install_upgrade_uninstall_preserve_user_data(self):
        data, app, original = self.fixture()
        config = (data / "Save/HypeRate.json").read_bytes()
        installer.install(data, app)
        installer.install(data, app)
        self.assertEqual((data / "Save/Preferences.ini").read_bytes().count(b"app.hyperate.io"), 1)
        self.assertEqual((data / "Save/HypeRate.json").read_bytes(), config)
        self.assertTrue(list((data / "Save/HypeRateAddonBackups").rglob("HypeRate.json")))
        self.assertEqual((app / "Contents/Resources/Themes/Simply Love/Modules/unrelated.lua").read_text(), "untouched")
        self.assertEqual(len(json.loads((data / "Save/HypeRateAddonInstall.json").read_text())["files"]), 6)
        installer.uninstall(data)
        self.assertEqual((data / "Save/Preferences.ini").read_bytes(), original)
        self.assertEqual((data / "Save/HypeRate.json").read_bytes(), config)
        self.assertFalse((data / "Themes/Simply Love/Modules/HypeRate.lua").exists())
        self.assertTrue(list((data / "Save/HypeRateAddonBackups").rglob("HypeRate.lua")))

    def test_local_modifications_are_not_overwritten(self):
        data, app, _ = self.fixture()
        installer.install(data, app)
        module = data / "Themes/Simply Love/Modules/HypeRate.lua"
        module.write_text("-- local customization")
        with self.assertRaises(ValueError):
            installer.install(data, app)
        with self.assertRaises(ValueError):
            installer.uninstall(data)
        self.assertEqual(module.read_text(), "-- local customization")

    def test_existing_host_not_removed_on_uninstall(self):
        data, app, _ = self.fixture()
        original = b"[Options]\nHttpAllowHosts=app.hyperate.io,example.org\n"
        (data / "Save/Preferences.ini").write_bytes(original)
        installer.install(data, app)
        installer.uninstall(data)
        self.assertEqual((data / "Save/Preferences.ini").read_bytes(), original)

    def test_symlink_to_app_is_rejected(self):
        data, app, _ = self.fixture()
        theme = data / "Themes/Simply Love"
        theme.parent.mkdir()
        theme.symlink_to(app / "Contents/Resources/Themes/Simply Love", target_is_directory=True)
        with self.assertRaises(ValueError):
            installer.install(data, app)


if __name__ == "__main__":
    unittest.main()

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import itg_paths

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
        try:
            theme.symlink_to(app / "Contents/Resources/Themes/Simply Love", target_is_directory=True)
        except OSError:
            self.skipTest("This account cannot create symbolic links")
        with self.assertRaises(ValueError):
            installer.install(data, app)

    def test_platform_defaults(self):
        home = Path("test-home")
        self.assertEqual(itg_paths.default_data_dir("darwin", home, {}), home / "Library/Application Support/ITGmania")
        self.assertEqual(itg_paths.default_data_dir("linux", home, {}), home / ".itgmania")
        self.assertEqual(itg_paths.default_data_dir("win32", home, {"APPDATA":"roaming"}), Path("roaming/ITGmania"))
        self.assertEqual(itg_paths.default_data_dir("win32", home, {}), home / "AppData/Roaming/ITGmania")

    def test_windows_linux_and_portable_install(self):
        for platform in ("win32", "linux", "darwin"):
            with self.subTest(platform=platform):
                data, app, original = self.fixture()
                # Portable macOS keeps data beside the app; others use the game root.
                portable = app.parent if platform == "darwin" else app.parent / "game"
                if platform != "darwin":
                    (portable / "Themes/Simply Love/Modules").mkdir(parents=True)
                    (portable / "Themes/Simply Love/Modules/README.md").write_text("Fixture")
                    game = portable
                else:
                    game = app
                (portable / "Portable.ini").touch()
                (portable / "Save").mkdir()
                (portable / "Save/Preferences.ini").write_bytes(original)
                with patch.object(itg_paths.sys, "platform", platform):
                    found, _ = itg_paths.resolve_layout(game_dir=game)
                    self.assertEqual(found, portable.resolve())
                    installer.install(found, game)
                    installer.install(found, game)
                    installer.uninstall(found)
                    self.assertEqual((portable / "Save/Preferences.ini").read_bytes(), original)
                    with self.assertRaises(ValueError):
                        itg_paths.resolve_layout(data_dir=data, game_dir=game)

    def test_ambiguous_detection_requires_choice(self):
        data, app, _ = self.fixture()
        with patch.object(itg_paths, "game_candidates", return_value=[app, app.parent / "other"]):
            with self.assertRaisesRegex(ValueError, "Multiple games"):
                itg_paths.resolve_layout(data)

    def test_interactive_game_path_detects_portable_data(self):
        data, app, _ = self.fixture()
        portable = app.parent
        (portable / "Portable.ini").touch()
        (portable / "Save").mkdir()
        (portable / "Save/Preferences.ini").write_text("[Options]\n")
        with patch.object(itg_paths, "game_candidates", return_value=[]), \
             patch("builtins.input", return_value=str(app)):
            found, _ = itg_paths.resolve_layout(interactive=True)
        self.assertEqual(found, portable.resolve())

    def test_uninstall_without_installed_game(self):
        data, app, _ = self.fixture()
        installer.install(data, app)
        with patch.object(itg_paths, "game_candidates", return_value=[]):
            found, game = itg_paths.resolve_layout(data, need_theme=False)
        self.assertEqual(found, data.resolve())
        self.assertIsNone(game)
        installer.uninstall(found)

    def test_missing_game_or_preferences_does_not_create_directories(self):
        data, app, _ = self.fixture()
        missing = data / "missing"
        with self.assertRaises(ValueError):
            itg_paths.resolve_layout(missing, app)
        self.assertFalse(missing.exists())

    def test_windows_process_check_is_case_insensitive(self):
        import subprocess
        with patch.object(installer.sys, "platform", "win32"), patch.object(installer.subprocess, "run") as run:
            run.return_value = subprocess.CompletedProcess([], 0, stdout=b'"ITGmania.exe","123"\r\n')
            self.assertTrue(installer.running())
            run.return_value.stdout = b'INFO: No tasks are running.\r\n'
            self.assertFalse(installer.running())

    def test_unix_process_check_errors_are_not_ignored(self):
        import subprocess
        with patch.object(installer.sys, "platform", "linux"), patch.object(installer.subprocess, "run") as run:
            for code, expected in ((0, True), (1, False)):
                run.return_value = subprocess.CompletedProcess([], code)
                self.assertEqual(installer.running(), expected)
            run.return_value.returncode = 2
            with self.assertRaises(ValueError):
                installer.running()

    @unittest.skipUnless(sys.platform == "win32", "Windows junctions")
    def test_windows_junction_is_rejected(self):
        import subprocess
        data, app, _ = self.fixture()
        theme = data / "Themes/Simply Love"
        theme.parent.mkdir()
        bundled = app / "Contents/Resources/Themes/Simply Love"
        subprocess.run(["cmd", "/d", "/c", "mklink", "/J", str(theme), str(bundled)],
                       check=True, capture_output=True)
        with self.assertRaisesRegex(ValueError, "junction"):
            installer.install(data, app)
        self.assertFalse((bundled / "Modules/HypeRate.lua").exists())

    def test_save_symlink_is_rejected_before_writes(self):
        data, app, _ = self.fixture()
        save = data / "Save"
        external = data.parent / "external-save"
        save.rename(external)
        original = (external / "Preferences.ini").read_bytes()
        try:
            save.symlink_to(external, target_is_directory=True)
        except OSError:
            self.skipTest("This account cannot create symbolic links")
        with self.assertRaisesRegex(ValueError, "symlink"):
            installer.install(data, app)
        self.assertEqual((external / "Preferences.ini").read_bytes(), original)
        self.assertFalse((data / "Themes").exists())


if __name__ == "__main__":
    unittest.main()

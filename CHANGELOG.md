# Changelog

## 0.7.1 — Mac launch fix

- Use PyInstaller's supported default ad-hoc signing mode for Mac builds. The explicit `--codesign-identity -` option in 0.7.0 enabled incompatible Developer ID runtime options and could block the embedded Python library on launch.
- Check the Mac signature mode during packaging and test the app through LaunchServices, matching normal Finder launches.
- Update OBS setup/recovery messages for the standalone application.
- English browser setup page, OBS overlay, connection states, sample preview and accessibility labels.
- Stop browser reception and clear readings when the local starter stops; restarting reconnects with a fresh history.

## 0.7.0 — Standalone desktop installers

- Graphical installer with game/data-folder selection, install/update, uninstall and optional OBS server controls.
- Bundled Python and Tcl/Tk: Windows x64 EXE, macOS Apple Silicon/Intel DMGs and Linux x86_64 AppImage.
- Remembered installation locations, using the existing backups and settings-preservation logic.
- Native GitHub Actions builds with frozen GUI, install/update/uninstall and HTTP asset self-tests.
- Tagged releases upload all four tested native assets and a dedicated checksum file.
- Ad-hoc Mac signatures; no Apple notarization or Windows publisher signature in these builds.

## 0.6.0 — Cross-platform installers

- Install, uninstall and optional OBS starters for Windows, macOS and Linux.
- Standard user-data paths and existing portable installations, with explicit path overrides and interactive selection.
- Shared path detection for the addon installer and OBS helper; Python 3.9+ with no pip dependencies.
- Retained backups, personal settings, local-change protection, plus Windows junction checks.
- Automated installer/HTTP checks on all three platforms, and updated English/German installation guides.

## 0.5.0 — Initial public release

- Two-line in-game heart-rate banner using Simply Love's Wendy typography.
- Live BPM, connection status, a 60-second graph, and change over 30 seconds.
- Adjustable banner height and left inset, with a compact HUD alternative.
- Independent compact positions for menus, selection, gameplay, and results.
- Full-width game presentation below the banner, without added side bars.
- F8 device-ID entry and F9 display editor with save/cancel.
- Automatic reconnect, stale-reading removal, and a bundled application key for ID-only setup.
- macOS installer/uninstaller with backups and preservation of personal settings.
- Optional loopback-only OBS browser source and labelled simulated preview.
- English documentation, example-data screenshots, and automated Lua/Python/JavaScript checks.

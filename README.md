# HypeRate for ITGmania

**Your live heart rate, right above the dance floor.**

A standalone [Simply Love](https://github.com/Simply-Love/Simply-Love-SM5) module for [ITGmania](https://www.itgmania.com/), with a compact two-line heart-rate banner, a 60-second history, and the change over the last 30 seconds. Enter your HypeRate ID and start playing.

[Website](https://itgmania.hyperate.io/) · [Download the latest release](https://github.com/HypeRate/itgmania/releases/latest) · [Deutsch](docs/README.de.md) · [Report a bug](https://github.com/HypeRate/itgmania/issues/new/choose)

![HypeRate's two-line banner above ITGmania's Simply Love menu, using simulated readings](docs/images/itgmania-banner.png)

*In-game screenshot with clearly labelled demo readings. Documentation screenshots do not contain recorded personal heart-rate data.*

## Features

- **Live BPM and connection status.** Automatic reconnects and clear waiting, offline, and stale-data states.
- **A two-line banner that fits the theme.** Uses Simply Love's existing Wendy font, with an adjustable height and left inset.
- **Context for viewers.** See how the current reading compares with 30 seconds ago, alongside a rolling 60-second history.
- **An optional compact HUD.** Separate saved positions for the main menu, song/course selection, gameplay, and results.
- **No theme patches or engine build.** Installs through Simply Love's module system. The game module needs no companion process.
- **Optional OBS browser source.** Add a separate pulse band between your foot camera and game capture.
- **One ID, no API-key setup.** The distributed HypeRate application key is included.

## Requirements

| Component | Support |
| --- | --- |
| ITGmania | Tested with **1.3.0**; requires its networking API |
| Theme | Tested with **Simply Love 5.9.0**, with module support |
| Desktop installer / optional OBS server | Standalone Windows, macOS and Linux downloads; **no Python installation needed** |
| Platform validation | In-game checks on macOS; automated installer/HTTP checks on all three systems |
| Heart-rate source | A HypeRate device/app actively broadcasting under your device/session ID |

This is not a generic StepMania addon or an addon for every ITGmania theme. The in-game interface follows the theme language: German for `de`, English otherwise. The desktop installer, browser setup page and OBS overlay use English.

## Quick start

1. Download the standalone installer for your system from [Releases](https://github.com/HypeRate/itgmania/releases/latest):

   | System | Download | Open it |
   | --- | --- | --- |
   | Windows x64 | `…-Windows-x64.exe` | Double-click the EXE |
   | Mac with Apple Silicon | `…-macOS-arm64.dmg` | Open the DMG, drag the app to Applications, then open it |
   | Mac with Intel | `…-macOS-x64.dmg` | Open the DMG, drag the app to Applications, then open it |
   | Linux x86_64 | `…-Linux-x86_64.AppImage` | Allow execution in the file's Properties, then double-click |

2. Start ITGmania once, then **quit it**. In the HypeRate window, select your **ITGmania game folder containing `Themes`** (the `.app` on macOS). Common locations are detected automatically; an optional custom data-folder field supports other setups.
3. Click **Install / Update**. The window shows the result and the backup location.
4. Start ITGmania. Press **F8** in the main menu, enter your **HypeRate device/session ID**, and press **Enter**. Keep the HypeRate app/device broadcasting; the banner changes to **Live** when measurements arrive.

**Python and the graphical toolkit are bundled.** Users do not need Python, pip, npm or a terminal to install the addon. Run the installer as your normal user. The same application also offers **Uninstall** and **Start OBS pulse band**. It remembers your selected folders for later use.

Depending on your keyboard settings, use **Fn + F8/F9**. The ID is case-sensitive; enter the ID itself, not a complete widget URL.

![Standalone HypeRate installer window with example game and data folders](docs/images/desktop-installer.png)

*Installer screenshot from the isolated Linux preview, using example paths.*

### First launch and platform notes

The Windows EXE is unsigned. Mac apps use an ad-hoc signature and are **not Apple-notarized**, so the system may require approval on first launch. Apple's [instructions for opening an unnotarized app](https://support.apple.com/en-us/102445) describe the Privacy & Security → Open Anyway action.

Linux downloads target x86_64 desktop systems with glibc 2.35+ (for example Ubuntu 22.04 or newer) and an X11/XWayland display. AppImage files may need **Properties → Permissions → Allow executing as a program** once; see the [AppImage quickstart](https://docs.appimage.org/introduction/quickstart.html). If FUSE mounting is unavailable, the AppImage also supports `--appimage-extract-and-run`. Native builds are checked on Windows Server 2022, macOS 15 (both architectures), and Ubuntu 22.04. Other CPU architectures and sandboxed game packages are not covered by these binaries.

### Standard and portable installations

| System | Default data folder |
| --- | --- |
| Windows | `%APPDATA%\ITGmania` |
| macOS | `~/Library/Application Support/ITGmania` |
| Linux | `~/.itgmania` |
| Portable | The game folder containing `Portable.ini` and `Save` (beside the `.app` on macOS) |

The installer follows an existing `Portable.ini`; it does not create one or switch the game into portable mode. Portable Windows/Linux installs must be in a folder your user can write to. Custom, sandboxed or distribution-specific locations can be supplied explicitly. There is no recursive disk scan.

The graphical installer detects an existing portable marker when you select the game and shows the resulting data folder. The optional custom data folder must agree with the portable marker. Installation, removal and the OBS server use the same selected location.

<details>
<summary>Optional source/script installation (requires Python 3.9+)</summary>

The `HypeRate-ITGmania-v0.7.1.zip` source package retains the original script starters for developers and existing workflows:

| System | Install | Uninstall | Optional OBS server |
| --- | --- | --- | --- |
| Windows | `Install Windows.cmd` | `Uninstall Windows.cmd` | `Stream-Overlay Windows.cmd` |
| macOS | `Install macOS.command` | `Uninstall macOS.command` | `Stream-Overlay macOS.command` |
| Linux | `sh "Install Linux.sh"` | `sh "Uninstall Linux.sh"` | `sh "Stream-Overlay Linux.sh"` |

From the fully extracted package:

```sh
python3 tools/install.py install --interactive
python3 tools/install.py install --game-dir "/path/to/itgmania"
python3 tools/install.py install --game-dir "/path/to/itgmania" --data-dir "/path/to/user-data"
python3 tools/desktop.py
```

On Windows use `py -3` in place of `python3`. `--app` remains an alias for `--game-dir`. For portable script installations, select the same game with `--game-dir` each time. The CLI installer needs `pgrep` on macOS/Linux (usually supplied by `procps` on Linux). Running the desktop UI from source also needs Tk, usually `python3-tk` on Linux. No pip dependencies are needed to run the source tools.

</details>

Six Lua files are installed under the selected data folder:

```text
Themes/Simply Love/Modules/
  HypeRate.lua
  HypeRate/
    client.lua
    config.lua
    history.lua
    settings.lua
    viewport.lua
```

ITGmania merges user theme files with its bundled resources. The installer adds `app.hyperate.io` to `HttpAllowHosts` in `Save/Preferences.ini`, preserving existing entries. Existing files and settings are backed up under `Save/HypeRateAddonBackups/`. It does not replace Simply Love's own scripts or modify the macOS app bundle, and refuses to overwrite locally modified module files. On portable Windows/Linux installs, the module goes directly into that game's `Themes` folder.

### Updating and uninstalling

Quit ITGmania and run the new release's installer again for the same game/data folder. Your ID and compact positions are retained. Upgrading from the earlier three-line banner converts its height once; the old default of 64 becomes 44.

Open the desktop application, select the same game/data folder and click **Uninstall**. Script users can still run the matching Uninstall starter or `python3 tools/install.py uninstall --interactive`.

Installed module files are moved into a backup. The host permission is removed only if this installer originally added it. Your personal `Save/HypeRate.json` remains in place. `--data-dir` also allows removal when the original game application is no longer installed.

## Make it fit your layout

Press **F9** in the main menu, song/course selection, or a supported result screen.

| Key | Action |
| --- | --- |
| **F8** | Change the HypeRate ID; an empty ID stops reception |
| **F9** | Open the display editor |
| **Left / Right** | Adjust the banner's left inset; move the HUD in compact mode |
| **Up / Down** | Move the compact HUD |
| **+ / −** | Adjust banner height or compact HUD size |
| **B** | Switch between the banner and compact HUD while editing |
| **Tab** | Select a screen context while editing the compact HUD |
| **R** | Restore the default banner height/inset or automatic compact position |
| **Enter / F9** | Save |
| **Esc** | Discard the current editing session |

![The in-game display editor, showing height, indentation, and compact-mode controls](docs/images/display-settings.png)

The banner defaults to **44 of the game's 480 logical vertical units**, adjustable from 36 to 60. The reading block starts 76 logical units from the left edge, adjustable from 16 to 160. The game keeps its full width and is fitted vertically below the banner, so there are no added side bars. This changes presentation only; game timing and display-resolution preferences are not changed.

Editing is disabled during gameplay. You can configure the compact gameplay position from the menu using Tab. Esc restores all changes in the current session, including mode, height, inset, and context-specific positions.

## What the numbers mean

The banner shows **BPM**, not the song's BPM. The comparison is the change over **30 seconds before the latest measurement**, rounded to whole BPM. It stays empty while the first 30 seconds are collected.

For irregular updates, the comparison interpolates between adjacent received measurements. A gap longer than 15 seconds is not bridged. The graph shows the last 60 seconds of received data, with at most one plotted sample per second and an automatically labelled BPM scale. After 15 seconds without a new reading, the current BPM is hidden rather than shown as live.

The history is a heart-rate trend, not an ECG or a medical effort-zone assessment. Restarting, reloading the browser source, or changing the ID starts a new history.

### Connection states

| Status | Meaning |
| --- | --- |
| Enter ID | Press F8 and enter a device/session ID |
| Connecting / Joining | Opening the connection and subscribing to your channel |
| Waiting for pulse | Subscribed successfully; no valid measurement received yet |
| Live | Recent heart-rate measurements are arriving |
| No recent pulse | No new measurement for 15 seconds |
| Offline | Retrying automatically, with a delay of 2–30 seconds |
| Access rejected | HypeRate rejected the subscription; retries continue |
| Host not allowed | Networking is disabled or the HypeRate host is not permitted |

If it stays on **Waiting for pulse**, check that the HypeRate source is still broadcasting and that you used its device/session ID. A successful channel subscription alone does not confirm that a sensor is sending data.

## Optional OBS pulse band

The in-game banner is already visible in a game capture. For a separate foot-camera/game composition, the package also includes an independent browser overlay.

1. Open the desktop application, select the same game/data folder used during installation, and click **Start OBS pulse band**. Keep the window open during the recording/stream.
2. Add an OBS **Browser Source**, with “Local file” disabled.
3. Set the URL to **`http://127.0.0.1:8123/overlay`**, width **1080**, height **360**.
4. Place and scale it between your foot camera and game capture.
5. Leave “Shutdown source when not visible” and “Refresh browser source when scene becomes active” off to retain its history between scenes.

It reads the ID already saved by the game and checks for changes every three seconds. You do not need to enter your ID or key again. ITGmania can be closed while this source runs, but the HypeRate app/device must keep broadcasting.

The setup page is at `http://127.0.0.1:8123/`. `/preview` is a clearly marked **simulated-data preview** with no HypeRate connection; use `/overlay` for live recordings. Click **Stop OBS pulse band** or close the desktop application to stop the server. With a script starter, use **Ctrl+C**.

For a different port or ITGmania data folder:

```sh
python3 tools/stream_server.py --port 8123 --data-dir "$HOME/Library/Application Support/ITGmania"
```

The server binds to `127.0.0.1`. The desktop application includes its runtime; the optional script starter uses Python’s standard library. The game module works independently of this optional server.

## Manual installation

With the game closed, copy the contents of `addon/Modules/` into the **active Simply Love theme's** `Modules` directory. Do not replace the theme's existing files.

Add the host to the existing `[Options]` configuration in the game's `Save/Preferences.ini`, preserving your existing host list:

```ini
[Options]
HttpEnabled=1
HttpAllowHosts=*.groovestats.com,*.itgmania.com,app.hyperate.io
```

Restart ITGmania and press F8. Automated installers are available on all three platforms; use `python3 tools/install.py --help` for custom locations. Actual gameplay has so far been verified on macOS only.

## Data and the application key

The addon stores your ID and display preferences in `Save/HypeRate.json`. The desktop application separately remembers the selected installation folders in `HypeRate-ITGmania/desktop.json` under Application Support (macOS), AppData (Windows), or the XDG config folder (Linux); this file contains no ID or pulse data. Up to 60 seconds of heart-rate history stays in memory; no pulse-history files are written. Connections go directly to HypeRate over WSS. The optional browser source maintains its own history and connection.

**The bundled application key in `config.lua` is intentionally public**, allowing ID-only setup. It can be read from this repository and from downloaded packages. It is not a private user credential; never add your own private keys or personal settings to a pull request. Future key changes may require an addon update.

Recording or publishing the visible heart rate is controlled by your recording/streaming software.

## Development

Lua targets the game's **Lua 5.1** syntax. Run all checks without a sensor, network access to HypeRate, or an engine build:

```sh
lua tests/client_test.lua
lua tests/module_test.lua
lua tests/history_test.lua
python3 -m unittest discover -s tests -p '*_test.py'
node --test tests/stream_test.mjs
python3 tools/package.py
```

The JavaScript checks require Node.js 22+. Installer/HTTP tests use temporary directories, not your real game settings. See [validation and limitations](VALIDATION.md), [contribution guidance](CONTRIBUTING.md), and the [changelog](CHANGELOG.md).

Standalone downloads are built by [Desktop installers](.github/workflows/desktop.yml) using [PyInstaller](https://pyinstaller.org/). Each native binary runs its own GUI/install/update/uninstall/HTTP self-test against a temporary synthetic game before upload. Tagged builds attach all four native downloads and `SHA256SUMS-native.txt` to an existing GitHub release. See [native build instructions](packaging/README.md).

An optional live integration probe is available as `node tools/probe.mjs YOUR_ID`. It prints event/status information and a count of received measurements, without printing tokens or BPM values. It requires an actively broadcasting device and is not part of CI.

## Credits and license

Addon code is licensed under [MIT](LICENSE). Standalone downloads include third-party runtime components; see [distribution notices](packaging/THIRD_PARTY_NOTICES.md). Built for [ITGmania](https://www.itgmania.com/) and [Simply Love](https://github.com/Simply-Love/Simply-Love-SM5), using [HypeRate](https://www.hyperate.io/). Theme artwork and Wendy font files are not included in the addon; the screenshots depict those projects in use and their respective rights remain with their owners.

Installer path references: ITGmania 1.3.0 [Windows mounts](https://github.com/itgmania/itgmania/blob/v1.3.0/src/arch/ArchHooks/ArchHooks_Win32Static.cpp), [Linux mounts](https://github.com/itgmania/itgmania/blob/v1.3.0/src/arch/ArchHooks/ArchHooks_Unix.cpp), [macOS mounts](https://github.com/itgmania/itgmania/blob/v1.3.0/src/arch/ArchHooks/ArchHooks_MacOSX.mm).

References: [Simply Love modules](https://github.com/Simply-Love/Simply-Love-SM5/blob/itgmania-release/Modules/README.md), [ITGmania networking](https://github.com/itgmania/itgmania/blob/v1.3.0/src/NetworkManager.cpp), [HypeRate WebSocket protocol](https://github.com/alexholzreiter/HypeRate-Websocket-API/blob/main/docs/WEBSOCKET_API.md), [OBS Browser Source](https://obsproject.com/kb/browser-source).

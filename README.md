# HypeRate for ITGmania

**Your live heart rate, right above the dance floor.**

A standalone [Simply Love](https://github.com/Simply-Love/Simply-Love-SM5) module for [ITGmania](https://www.itgmania.com/), with a compact two-line heart-rate banner, a 60-second history, and the change over the last 30 seconds. Enter your HypeRate ID and start playing.

[Download the latest release](https://github.com/HypeRate/itgmania/releases/latest) · [Deutsch](docs/README.de.md) · [Report a bug](https://github.com/HypeRate/itgmania/issues/new/choose)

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
| Installer / optional OBS server | **Python 3.9+**, standard library only; Windows, macOS and Linux |
| Platform validation | In-game checks on macOS; automated installer/HTTP checks on all three systems |
| Heart-rate source | A HypeRate device/app actively broadcasting under your device/session ID |

This is not a generic StepMania addon or an addon for every ITGmania theme. The in-game interface follows the theme language: German for `de`, English otherwise. The optional browser overlay currently has German interface text.

## Quick start

1. Download and **extract the complete ZIP** from [Releases](https://github.com/HypeRate/itgmania/releases/latest).
2. Install **Python 3.9 or newer** if needed, then start ITGmania once and **quit it**.
3. Run the installer for your system:

   | System | Install | Uninstall | Optional OBS server |
   | --- | --- | --- | --- |
   | Windows | `Install Windows.cmd` | `Uninstall Windows.cmd` | `Stream-Overlay Windows.cmd` |
   | macOS | `Install macOS.command` | `Uninstall macOS.command` | `Stream-Overlay macOS.command` |
   | Linux | `sh "Install Linux.sh"` | `sh "Uninstall Linux.sh"` | `sh "Stream-Overlay Linux.sh"` |

4. The starter detects common installation folders. If it asks, enter your **ITGmania game folder containing `Themes`** (on macOS, the `.app`). For multiple detected games, select the one you actually use. It prints the selected data folder.
5. Start ITGmania. Press **F8** in the main menu, enter your **HypeRate device/session ID**, and press **Enter**. Keep the HypeRate app/device broadcasting; the banner changes to **Live** when measurements arrive.

On Windows, install Python from [python.org](https://www.python.org/downloads/windows/) with its launcher or PATH option enabled. On macOS, use [Python for macOS](https://www.python.org/downloads/macos/). On Linux, install `python3` and `pgrep` (usually the `procps` package) using your package manager. These are Python-based installers, not bundled standalone executables; no pip/npm packages are needed. Run them as your normal user.

Depending on your keyboard settings, use **Fn + F8/F9**. The ID is case-sensitive; enter the ID itself, not a complete widget URL.

### Standard and portable installations

| System | Default data folder |
| --- | --- |
| Windows | `%APPDATA%\ITGmania` |
| macOS | `~/Library/Application Support/ITGmania` |
| Linux | `~/.itgmania` |
| Portable | The game folder containing `Portable.ini` and `Save` (beside the `.app` on macOS) |

The installer follows an existing `Portable.ini`; it does not create one or switch the game into portable mode. Portable Windows/Linux installs must be in a folder your user can write to. Custom, sandboxed or distribution-specific locations can be supplied explicitly. There is no recursive disk scan.

From a terminal, inside the extracted package:

```sh
python3 tools/install.py install --interactive
python3 tools/install.py install --game-dir "/path/to/itgmania"
python3 tools/install.py install --game-dir "/path/to/itgmania" --data-dir "/path/to/user-data"
```

On Windows use `py -3` in place of `python3`. `--app` remains an alias for `--game-dir` for existing macOS commands. For a portable installation, specify `--game-dir` on every install/uninstall/OBS invocation, or use the interactive starter and select that game. The installer refuses a conflicting explicit data folder.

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

Run the matching **Uninstall** starter from the table, or:

```sh
python3 tools/install.py uninstall --interactive
python3 tools/install.py uninstall --game-dir "/path/to/portable-itgmania"
```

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

1. Run the **Stream-Overlay** starter for your system from the table above. Select the same game/data folder used during installation. Keep its terminal window open during the recording/stream.
2. Add an OBS **Browser Source**, with “Local file” disabled.
3. Set the URL to **`http://127.0.0.1:8123/overlay`**, width **1080**, height **360**.
4. Place and scale it between your foot camera and game capture.
5. Leave “Shutdown source when not visible” and “Refresh browser source when scene becomes active” off to retain its history between scenes.

It reads the ID already saved by the game and checks for changes every three seconds. You do not need to enter your ID or key again. ITGmania can be closed while this source runs, but the HypeRate app/device must keep broadcasting.

The setup page is at `http://127.0.0.1:8123/`. `/preview` is a clearly marked **simulated-data preview** with no HypeRate connection; use `/overlay` for live recordings. Stop the local server with **Ctrl+C**.

For a different port or ITGmania data folder:

```sh
python3 tools/stream_server.py --port 8123 --data-dir "$HOME/Library/Application Support/ITGmania"
```

The server uses only Python's standard library and binds to `127.0.0.1`. There are no npm or pip dependencies. The game module works independently of this optional server.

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

The addon stores your ID and display preferences in `Save/HypeRate.json`. Up to 60 seconds of heart-rate history stays in memory; no pulse-history files are written. Connections go directly to HypeRate over WSS. The optional browser source maintains its own history and connection.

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

An optional live integration probe is available as `node tools/probe.mjs YOUR_ID`. It prints event/status information and a count of received measurements, without printing tokens or BPM values. It requires an actively broadcasting device and is not part of CI.

## Credits and license

Addon code is licensed under [MIT](LICENSE). Built for [ITGmania](https://www.itgmania.com/) and [Simply Love](https://github.com/Simply-Love/Simply-Love-SM5), using [HypeRate](https://www.hyperate.io/). Theme artwork and Wendy font files are not included in the addon; the screenshots depict those projects in use and their respective rights remain with their owners.

Installer path references: ITGmania 1.3.0 [Windows mounts](https://github.com/itgmania/itgmania/blob/v1.3.0/src/arch/ArchHooks/ArchHooks_Win32Static.cpp), [Linux mounts](https://github.com/itgmania/itgmania/blob/v1.3.0/src/arch/ArchHooks/ArchHooks_Unix.cpp), [macOS mounts](https://github.com/itgmania/itgmania/blob/v1.3.0/src/arch/ArchHooks/ArchHooks_MacOSX.mm).

References: [Simply Love modules](https://github.com/Simply-Love/Simply-Love-SM5/blob/itgmania-release/Modules/README.md), [ITGmania networking](https://github.com/itgmania/itgmania/blob/v1.3.0/src/NetworkManager.cpp), [HypeRate WebSocket protocol](https://github.com/alexholzreiter/HypeRate-Websocket-API/blob/main/docs/WEBSOCKET_API.md), [OBS Browser Source](https://obsproject.com/kb/browser-source).

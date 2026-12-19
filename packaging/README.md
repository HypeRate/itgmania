# Native desktop builds

End users download the EXE, DMG or AppImage from Releases; Python and Tcl/Tk
are included. These instructions are for maintainers building those downloads.

## Build and test

Build on the target operating system using Python 3.12 and
`pip install -r packaging/requirements.txt`. Linux builds use Ubuntu 22.04
with `python3-tk`, `xvfb`, `xauth` and `desktop-file-utils`. macOS builds use
separate Apple Silicon and Intel runners; Windows builds target x64.

```sh
python packaging/build.py --output /path/to/output --work /path/to/empty-build-folder
python packaging/smoke.py /path/to/output
```

Use a fresh work folder for each build. The output folder contains the native
download, a build-result file and, after the smoke check, a JSON test report.
Only the native download and checksums are published as release downloads.
The build downloads the pinned AppImage tool (with a SHA-256 check) and collects
runtime license texts. Build tools are version-pinned in `requirements.txt`.

On the development Mac, place work/output/cache/temp folders on `/Volumes/DevData`.
GitHub runners use their own ephemeral `RUNNER_TEMP` directories. No Xcode,
Swift or ITGmania engine build is involved.

`tools/desktop.py --self-test --report FILE` creates a synthetic temporary game,
opens the actual Tk GUI, installs and updates the six bundled Lua files, serves
the bundled OBS assets on loopback, uninstalls, and checks that preferences and
the synthetic ID were preserved. It never uses a live HypeRate connection or
the user's real game folder. A frozen build must also report `frozen: true`.

The desktop application imports the same installer functions as the source
scripts. Frozen assets are read from PyInstaller's bundle directory. The OBS
server runs inside the application; closing the window shuts it down.

## GitHub release flow

1. Update `tools/runtime.py`'s version, documentation and changelog.
2. Push a branch. Both **Tests** and **Desktop installers** must pass.
3. Create a GitHub release for the matching `v…` tag and push the tag.
4. The tag workflow builds/tests all four packages, then attaches them and
   `SHA256SUMS-native.txt` to that existing release. It fails if any package is
   missing and does not overwrite existing release assets.

`workflow_dispatch` builds downloadable Actions artifacts without publishing.
Release uploads require the workflow's scoped `contents: write` permission.
Pull-request and branch builds have read-only repository permissions.

## Signing and compatibility

- macOS bundles receive an ad-hoc signature, verified by `codesign --verify`.
  Use PyInstaller's default signing mode: explicitly passing
  `--codesign-identity -` also enables runtime options that require an
  Apple-issued Developer ID and can prevent the embedded Python from loading.
  The build checks for that incompatible flag combination, and the smoke test
  launches the `.app` through LaunchServices (`open -W`), as Finder would.
  Developer ID signing/notarization is not configured. Gatekeeper can require
  explicit approval when opening a downloaded app.
- Windows EXEs do not have an Authenticode publisher signature; SmartScreen
  can request approval. The installer writes into the user's game/data folders
  and does not request elevation.
- Linux uses a PyInstaller folder inside an AppImage. The smoke check runs the
  AppImage with its extraction fallback under Xvfb; it does not prove that FUSE
  mounting works on every distribution. A desktop display and system graphics
  libraries are still required. The baseline is glibc 2.35 / Ubuntu 22.04.

Windows x64, macOS arm64/x64 and Linux x86_64 are the published architectures.
Actual gameplay validation remains separate from frozen-installer tests.

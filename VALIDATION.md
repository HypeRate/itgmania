# Validation

Version 0.5.0 was exercised on macOS with ITGmania 1.3.0 and Simply Love 5.9.0.

## Automated checks

- **24 client/compact-layout checks:** ID validation, correct-channel filtering, rejected or malformed readings, subscription status, stale data, keepalive, reconnect/backoff, callback lifetime, timeouts, aspect ratios, migration, and context-specific positions.
- **Module lifecycle/input checks:** persistent SystemLayer initialization, command-name collisions, ID entry, native input isolation during editing, save/cancel, banner height/inset, mode switching, and restoration of foreign actor wrappers.
- **History/banner checks:** 30-second warm-up, positive/negative change, interpolation for irregular updates, gaps, stale data, bounded memory, settings migration, and non-overlapping layout at 4:3 through ultrawide aspect ratios.
- **25 Python tests:** installer backups and upgrades, uninstall, preference preservation, symlink/local-change handling, platform-specific defaults, portable layouts, ambiguous discovery, process checks, local HTTP routes, ID changes, missing configuration, and host/origin restrictions.
- **11 JavaScript tests:** stream history/delta, gaps, stale readings, memory bounds, graph range, subscription protocol, keepalive, reconnect, ID changes, and overlay stop/restart after local-server loss.

All tests use synthetic IDs/readings or temporary directories. No live HypeRate device is needed for CI.

## Standalone desktop distributions (0.7.0)

The **Desktop installers** workflow builds native Windows x64, macOS arm64,
macOS x64 and Linux x86_64 downloads. Each build runs the actual frozen
application with its bundled Python/Tcl/Tk runtime. The check opens the Tk GUI,
installs and updates a synthetic portable game, compares all six installed Lua
files with bundled assets, checks the local OBS HTTP routes, uninstalls, and
verifies exact preservation of preferences and the synthetic ID.

This verifies the packaged application rather than only testing Python source.
The desktop self-test writes a JSON report, and publication requires all four
native jobs to pass. Mac app signatures are verified locally in their build job;
this is an ad-hoc integrity signature, not Apple notarization. Windows builds
are unsigned. Linux AppImages are tested with extraction under Xvfb, not with
FUSE mounting on a physical desktop.

## On-device checks

Verified in the installed game: startup, real live reception, ID entry, display editing, save/cancel, the two-line banner, compact display, and full-width presentation. The banner was observed during gameplay and on selection/result screens during development. Older compact-layout and initial banner variants were iterated based on on-device screenshots.

The optional browser overlay was checked in a browser with live reception, a completed 30-second comparison, rolling history, and a separately labelled simulated preview.

Public documentation screenshots use simulated readings, not recorded personal heart-rate data. The in-game screenshot fixture is only used for documentation and is not part of the distributed addon.

## Limits

- macOS is the only platform tested with the actual game. Version 0.6.0 adds Windows/Linux installers and OBS starters; automated Python tests run on Windows, macOS and Linux with Python 3.9 and 3.12. This does not constitute on-device gameplay validation on Windows/Linux.
- Designed for Simply Love's module system, not arbitrary themes or stock StepMania.
- A single device/channel per addon instance; no per-song statistics or saved pulse history.
- The banner reserves vertical space by fitting the game vertically below it. Full width is retained.
- Server availability, sensor transmission, device-ID correctness, and application-key activation remain external requirements.
- OBS instructions target its Browser Source. No automatic changes are made to OBS scenes.

Run commands are listed in the main [README](README.md).

## Mac device validation (0.7.1)

On macOS 27.3 / Apple Silicon, the 0.7.0 download failed to open because its
explicit ad-hoc signing option incorrectly enabled Developer ID runtime options.
The corrected 0.7.1 app was opened normally from Applications, used to update an
existing ITGmania 1.3.0 / Simply Love 5.9.0 installation through its GUI, and used
to start the optional local OBS server. All six installed Lua files matched the
package; the ID/layout JSON and Preferences.ini remained byte-for-byte unchanged.
The game restarted with live reception, and the browser band displayed live
measurements, a rolling graph and a completed 30-second change. No personal IDs,
measurement values or device screenshots are published in these notes.

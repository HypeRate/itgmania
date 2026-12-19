#!/usr/bin/env python3
"""Install or remove HypeRate on Windows, macOS and Linux (Python 3.9+)."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
from datetime import datetime
try:
    from .itg_paths import has_theme, resources, resolve_layout
    from .runtime import asset_root
except ImportError:
    from itg_paths import has_theme, resources, resolve_layout
    from runtime import asset_root

HOST = "app.hyperate.io"
ROOT = asset_root()
MODULE_FILES = (
    "Modules/HypeRate.lua", "Modules/HypeRate/client.lua",
    "Modules/HypeRate/settings.lua", "Modules/HypeRate/config.lua",
    "Modules/HypeRate/history.lua", "Modules/HypeRate/viewport.lua",
)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".hyperate-tmp")
    with temp.open("wb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    temp.replace(path)


def update_hosts(data, remove=False):
    """Change only the Options/HttpAllowHosts key; preserve the rest byte-for-byte."""
    content = data.decode("utf-8-sig")
    newline = "\r\n" if "\r\n" in content else "\n"
    section = re.search(r"(?m)^\[Options\](?:\r?\n|$)", content)
    if not section:
        raise ValueError("Preferences.ini has no [Options] section")
    start = section.end()
    next_section = re.search(r"(?m)^\[", content[start:])
    end = start + next_section.start() if next_section else len(content)
    body = content[start:end]
    match = re.search(r"(?m)^HttpAllowHosts=([^\r\n]*)", body)
    if match:
        hosts = [h.strip() for h in match.group(1).split(",") if h.strip()]
        present = any(h.lower() in (HOST, "*.hyperate.io", "*") for h in hosts)
        if remove:
            hosts = [h for h in hosts if h.lower() != HOST]
        elif not present:
            hosts.append(HOST)
        else:
            return data, False
        body = body[:match.start(1)] + ",".join(hosts) + body[match.end(1):]
    elif not remove:
        body = "HttpAllowHosts=*.groovestats.com,*.itgmania.com," + HOST + newline + body
        present = False
    else:
        return data, False
    result = (content[:start] + body + content[end:]).encode("utf-8")
    if data.startswith(b"\xef\xbb\xbf"):
        result = b"\xef\xbb\xbf" + result
    return result, not remove and not present


def running():
    if sys.platform == "win32":
        result = subprocess.run(["tasklist", "/FI", "IMAGENAME eq ITGmania.exe", "/FO", "CSV", "/NH"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return b'"itgmania.exe"' in result.stdout.lower()
    result = subprocess.run(["pgrep", "-ix", "itgmania"], stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
    if result.returncode not in (0, 1):
        raise ValueError("Could not check running games. Install pgrep and try again.")
    return result.returncode == 0


def reject_symlinks(target, data_dir):
    target.relative_to(data_dir)
    candidate = target
    while candidate != data_dir:
        try:
            attributes = getattr(candidate.lstat(), "st_file_attributes", 0)
        except FileNotFoundError:
            attributes = 0
        if candidate.is_symlink() or attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
            raise ValueError("Refusing to modify through a symlink/junction: " + str(candidate))
        candidate = candidate.parent


def install(data_dir, app=None):
    prefs = data_dir / "Save/Preferences.ini"
    if not prefs.is_file():
        raise ValueError("Run ITGmania once first; Preferences.ini is missing")
    if not has_theme(data_dir) and (app is None or not has_theme(resources(app))):
        raise ValueError("Simply Love with module support was not found; check --game-dir")
    overlay = data_dir / "Themes/Simply Love"
    metadata = data_dir / "Save/HypeRateAddonInstall.json"
    for path in (prefs, metadata, data_dir / "Save/HypeRate.json", data_dir / "Save/HypeRateAddonBackups"):
        reject_symlinks(path, data_dir)
    old = json.loads(metadata.read_text(encoding="utf-8")) if metadata.exists() else {}
    if not isinstance(old, dict) or not isinstance(old.get("files", {}), dict):
        raise ValueError("Invalid installation manifest; restore it from a backup")
    previous = old.get("files", {})
    for relative in MODULE_FILES:
        source, target = ROOT / "addon" / relative, overlay / relative
        if not source.is_file():
            raise ValueError("Incomplete add-on package: " + relative)
        reject_symlinks(target, data_dir)
        if target.exists() and sha(target) != sha(source) and sha(target) != previous.get(relative):
            raise ValueError("Existing locally modified module; back it up first: " + str(target))
    updated, added = update_hosts(prefs.read_bytes())
    backup = data_dir / "Save/HypeRateAddonBackups" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup.mkdir(parents=True)
    shutil.copy2(prefs, backup / "Preferences.ini")
    settings = data_dir / "Save/HypeRate.json"
    if settings.is_file():
        shutil.copy2(settings, backup / "HypeRate.json")
    if metadata.exists():
        shutil.copy2(metadata, backup / metadata.name)
    for relative in MODULE_FILES:
        source, target = ROOT / "addon" / relative, overlay / relative
        if target.exists():
            dest = backup / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, dest)
        atomic_write(target, source.read_bytes())
    atomic_write(prefs, updated)
    manifest = {"version":1, "addedHost":old.get("addedHost", False) or added,
                "files":{r:sha(overlay/r) for r in MODULE_FILES}}
    atomic_write(metadata, (json.dumps(manifest, indent=2)+"\n").encode())
    print("Installed:", overlay / "Modules/HypeRate.lua")
    print("Preferences backup:", backup / "Preferences.ini")
    print("Start ITGmania. F8: HypeRate ID. F9: banner height / compact layout.")


def uninstall(data_dir):
    metadata = data_dir / "Save/HypeRateAddonInstall.json"
    if not metadata.is_file():
        raise ValueError("No installation manifest found; see manual uninstall in README.md")
    for path in (metadata, data_dir / "Save/Preferences.ini", data_dir / "Save/HypeRateAddonBackups"):
        reject_symlinks(path, data_dir)
    manifest = json.loads(metadata.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or not isinstance(manifest.get("files", {}), dict):
        raise ValueError("Invalid installation manifest; restore it from a backup")
    overlay = data_dir / "Themes/Simply Love"
    # Only remove files with our exact known names, never arbitrary manifest paths.
    for relative in MODULE_FILES:
        target = overlay / relative
        reject_symlinks(target, data_dir)
        if target.exists() and sha(target) != manifest.get("files", {}).get(relative):
            raise ValueError("Locally modified file; back it up first: " + str(target))
    prefs = data_dir / "Save/Preferences.ini"
    updated = update_hosts(prefs.read_bytes(), remove=True)[0] if manifest.get("addedHost") else None
    backup = data_dir / "Save/HypeRateAddonBackups" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup.mkdir(parents=True)
    shutil.copy2(prefs, backup / "Preferences.ini")
    for relative in MODULE_FILES:
        target = overlay / relative
        if target.exists():
            dest = backup / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(target), str(dest))
    if updated is not None:
        atomic_write(prefs, updated)
    shutil.move(str(metadata), str(backup / metadata.name))
    print("Uninstalled. Your ID and layout remain in Save/HypeRate.json.")
    print("Backup:", backup)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "uninstall"), nargs="?", default="install")
    parser.add_argument("--data-dir", type=Path, help="Data folder containing Save/Preferences.ini")
    parser.add_argument("--game-dir", "--app", dest="game_dir", type=Path,
                        help="Game folder containing Themes, or macOS ITGmania.app")
    parser.add_argument("--interactive", action="store_true", help="Ask for folders when auto-detection is inconclusive")
    args = parser.parse_args()
    try:
        if running():
            raise ValueError("Close ITGmania before installing or uninstalling.")
        data_dir, game = resolve_layout(args.data_dir, args.game_dir, interactive=args.interactive,
                                        need_theme=args.action == "install")
        print("Data folder:", data_dir)
        if args.action == "install":
            install(data_dir, game)
        else:
            uninstall(data_dir)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, "HypeRate: " + str(error) + "\n")


if __name__ == "__main__":
    main()

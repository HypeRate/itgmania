#!/usr/bin/env python3
"""Install the module into ITGmania's macOS user overlay, never the app bundle."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from datetime import datetime

HOST = "app.hyperate.io"
ROOT = Path(__file__).resolve().parents[1]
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
    return subprocess.run(["pgrep", "-x", "ITGmania"], stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL).returncode == 0


def reject_symlinks(target, data_dir):
    target.relative_to(data_dir)
    candidate = target
    while candidate != data_dir:
        if candidate.is_symlink():
            raise ValueError("Refusing to modify through a symlink: " + str(candidate))
        candidate = candidate.parent


def install(data_dir, app):
    prefs = data_dir / "Save/Preferences.ini"
    if not prefs.is_file():
        raise ValueError("Run ITGmania once first; Preferences.ini is missing")
    bundled = app / "Contents/Resources/Themes/Simply Love"
    if not (bundled / "Modules/README.md").is_file():
        raise ValueError("Simply Love with module support was not found in the app")
    overlay = data_dir / "Themes/Simply Love"
    metadata = data_dir / "Save/HypeRateAddonInstall.json"
    old = json.loads(metadata.read_text()) if metadata.exists() else {}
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
    manifest = json.loads(metadata.read_text())
    overlay = data_dir / "Themes/Simply Love"
    # Only remove files with our exact known names, never arbitrary manifest paths.
    for relative in MODULE_FILES:
        target = overlay / relative
        reject_symlinks(target, data_dir)
        if target.exists() and sha(target) != manifest.get("files", {}).get(relative):
            raise ValueError("Locally modified file; back it up first: " + str(target))
    prefs = data_dir / "Save/Preferences.ini"
    backup = data_dir / "Save/HypeRateAddonBackups" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup.mkdir(parents=True)
    shutil.copy2(prefs, backup / "Preferences.ini")
    for relative in MODULE_FILES:
        target = overlay / relative
        if target.exists():
            dest = backup / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(target), str(dest))
    if manifest.get("addedHost"):
        updated, _ = update_hosts(prefs.read_bytes(), remove=True)
        atomic_write(prefs, updated)
    shutil.move(str(metadata), str(backup / metadata.name))
    print("Uninstalled. Your ID and layout remain in Save/HypeRate.json.")
    print("Backup:", backup)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "uninstall"), nargs="?", default="install")
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--app", type=Path, default=Path("/Applications/ITGmania.app"))
    args = parser.parse_args()
    if sys.platform != "darwin":
        parser.error("The installer supports macOS. Use the manual instructions on Windows/Linux.")
    if running():
        parser.error("Close ITGmania before installing or uninstalling.")
    data_dir = args.data_dir or Path.home() / "Library/Application Support/ITGmania"
    try:
        if args.action == "install":
            install(data_dir.resolve(), args.app.resolve())
        else:
            uninstall(data_dir.resolve())
    except (OSError, ValueError) as error:
        parser.exit(1, "HypeRate: " + str(error) + "\n")


if __name__ == "__main__":
    main()

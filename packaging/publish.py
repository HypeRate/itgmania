"""Publish the four tested native assets; never silently replace a release asset."""
import argparse
import hashlib
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("directory", type=Path)
parser.add_argument("tag")
args = parser.parse_args()
names = [f"HypeRate-ITGmania-{args.tag}-{suffix}" for suffix in
         ("Windows-x64.exe", "macOS-arm64.dmg", "macOS-x64.dmg", "Linux-x86_64.AppImage")]
assets = [args.directory / name for name in names]
if not all(path.is_file() for path in assets):
    raise SystemExit("Native release is incomplete; all four platform assets are required.")
checksum = args.directory / "SHA256SUMS-native.txt"
checksum.write_text("".join(hashlib.sha256(path.read_bytes()).hexdigest() + "  " + path.name + "\n"
                            for path in assets), encoding="utf-8")
subprocess.run(["gh", "release", "view", args.tag], check=True)
subprocess.run(["gh", "release", "upload", args.tag, *(str(path) for path in [*assets, checksum])], check=True)

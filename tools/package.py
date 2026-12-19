#!/usr/bin/env python3
"""Package only the distributable add-on, without user settings or research."""
from pathlib import Path
import zipfile

root = Path(__file__).resolve().parents[1]
files = [*sorted((root / "addon").rglob("*.lua")), *sorted((root / "stream").glob("*")),
         *sorted(p for p in (root / "docs").rglob("*") if p.is_file() and p.suffix in (".md", ".png")),
         root / "README.md", root / "LICENSE", root / "CHANGELOG.md", root / "VALIDATION.md",
         root / "CONTRIBUTING.md", root / "SECURITY.md",
         root / "Install macOS.command", root / "Uninstall macOS.command",
         root / "Stream-Overlay macOS.command", root / "tools/stream_server.py",
         root / "tools/install.py", root / "tools/probe.mjs"]
output = root / "dist/HypeRate-ITGmania-v0.5.0.zip"
output.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
    for path in files:
        archive.write(path, "HypeRate-ITGmania/" + path.relative_to(root).as_posix())
print(output)

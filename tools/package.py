#!/usr/bin/env python3
"""Package only the distributable add-on, without user settings or research."""
from pathlib import Path
import hashlib
import zipfile
from runtime import VERSION

root = Path(__file__).resolve().parents[1]
files = [*sorted((root / "addon").rglob("*.lua")), *sorted((root / "stream").glob("*")),
         *sorted(p for p in (root / "docs").rglob("*") if p.is_file() and p.suffix in (".md", ".png")),
         root / "README.md", root / "LICENSE", root / "CHANGELOG.md", root / "VALIDATION.md",
         root / "CONTRIBUTING.md", root / "SECURITY.md",
         *sorted(p for p in (root / "packaging").glob("*") if p.is_file() and p.suffix in (".md", ".py", ".txt")),
         *sorted(root.glob("*.command")), *sorted(root.glob("*.cmd")), *sorted(root.glob("*.sh")),
         root / "tools/windows.cmd", root / "tools/itg_paths.py", root / "tools/stream_server.py",
         root / "tools/install.py", root / "tools/runtime.py", root / "tools/desktop.py", root / "tools/probe.mjs"]
output = root / f"dist/HypeRate-ITGmania-v{VERSION}.zip"
output.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
    for path in files:
        archive.write(path, "HypeRate-ITGmania/" + path.relative_to(root).as_posix())
print(output)
checksums = output.parent / "SHA256SUMS.txt"
checksums.write_text(hashlib.sha256(output.read_bytes()).hexdigest() + "  " + output.name + "\n", encoding="utf-8")
print(checksums)

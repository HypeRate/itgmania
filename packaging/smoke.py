"""Run the frozen application, including Tcl/Tk, against a synthetic game."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path)
args = parser.parse_args()
build = json.loads((args.output / "build-result.json").read_text(encoding="utf-8"))
report = args.output.resolve() / "self-test.json"
command = [build["executable"], "--self-test", "--report", str(report)]
if sys.platform == "darwin":
    app = Path(build["executable"]).parents[2]
    command = ["/usr/bin/open", "-n", "-W", str(app), "--args", "--self-test", "--report", str(report)]
elif sys.platform.startswith("linux"):
    command = ["xvfb-run", "-a", *command]
result = subprocess.run(command, env={**os.environ, "APPIMAGE_EXTRACT_AND_RUN":"1"}, timeout=180)
if not report.is_file():
    raise SystemExit(f"Frozen application did not write its self-test report (exit {result.returncode})")
test = json.loads(report.read_text(encoding="utf-8"))
print(json.dumps(test, indent=2))
assert result.returncode == 0 and test.get("ok") is True and test.get("frozen") is True, test

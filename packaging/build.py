#!/usr/bin/env python3
"""Build native desktop downloads on their respective OS, never cross-compile."""
import argparse
import hashlib
import importlib.metadata
import math
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from urllib.request import urlretrieve

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from runtime import VERSION


def run(*args, **kwargs):
    subprocess.run([str(a) for a in args], check=True, **kwargs)


def icon_files(work):
    from PIL import Image, ImageDraw
    icon = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    draw = ImageDraw.Draw(icon)
    draw.rounded_rectangle((8, 8, 1016, 1016), radius=220, fill="#0b1019")
    points = []
    for step in range(600):
        t = 2 * math.pi * step / 600
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t)
        points.append((512 + x * 22, 450 - y * 22))
    draw.polygon(points, fill="#ff087e")
    icon.save(work / "hyperate.png")
    icon.save(work / "hyperate.ico", sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])
    if sys.platform == "darwin":
        icon.save(work / "hyperate.icns")


def licenses(work):
    target = work / "licenses"
    target.mkdir()
    shutil.copy2(ROOT / "packaging/THIRD_PARTY_NOTICES.md", target)
    for name in ("pyinstaller", "pyinstaller-hooks-contrib", "pillow"):
        dist = importlib.metadata.distribution(name)
        for file in dist.files or []:
            if ".dist-info/" in file.as_posix() and any(word in file.name.lower() for word in ("license", "copying")):
                source = Path(dist.locate_file(file))
                if source.is_file():
                    shutil.copy2(source, target / (name + "-" + file.name))
    sources = {
        "Python-LICENSE.txt": f"https://raw.githubusercontent.com/python/cpython/v{platform.python_version()}/LICENSE",
        "Tcl-license.terms": "https://raw.githubusercontent.com/tcltk/tcl/core-8-6-branch/license.terms",
        "Tk-license.terms": "https://raw.githubusercontent.com/tcltk/tk/core-8-6-branch/license.terms",
        "AppImage-runtime-LICENSE": "https://raw.githubusercontent.com/AppImage/type2-runtime/main/LICENSE",
    }
    for name, url in sources.items():
        urlretrieve(url, target / name)
    return target


def build(output, work):
    output.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    icon_files(work)
    legal = licenses(work)
    binaries = work / "binaries"
    args = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed",
            "--name", "HypeRate ITGmania", "--distpath", str(binaries),
            "--workpath", str(work / "pyinstaller"), "--specpath", str(work),
            "--paths", str(ROOT / "tools")]
    for source, dest in [(ROOT / "addon", "addon"), (ROOT / "stream", "stream"),
                         (ROOT / "LICENSE", "."), (legal, "licenses")]:
        args += ["--add-data", f"{source}{os.pathsep}{dest}"]
    if sys.platform == "win32":
        args += ["--onefile", "--icon", str(work / "hyperate.ico")]
    elif sys.platform == "darwin":
        args += ["--onedir", "--icon", str(work / "hyperate.icns"),
                 "--osx-bundle-identifier", "io.hyperate.itgmania"]
    else:
        args += ["--onedir", "--icon", str(work / "hyperate.png")]
    args += [str(ROOT / "tools/desktop.py")]
    run(*args)
    if sys.platform == "win32":
        executable = binaries / "HypeRate ITGmania.exe"
        artifact = output / f"HypeRate-ITGmania-v{VERSION}-Windows-x64.exe"
        shutil.copy2(executable, artifact)
        executable = artifact
    elif sys.platform == "darwin":
        arch = "arm64" if platform.machine() == "arm64" else "x64"
        app = binaries / "HypeRate ITGmania.app"
        # With no Developer ID certificate configured, use PyInstaller's default
        # ad-hoc signing. Explicit --codesign-identity '-' incorrectly enables
        # hardened runtime, which requires an Apple-issued identity/Team ID.
        signature = subprocess.run(["codesign", "-dv", "--verbose=4", str(app)],
                                   check=True, capture_output=True, text=True).stderr
        if "Signature=adhoc" not in signature or "(adhoc,runtime)" in signature:
            raise ValueError("Expected default ad-hoc signing without Developer ID runtime options")
        stage = work / "dmg"
        stage.mkdir()
        shutil.copytree(app, stage / app.name, symlinks=True)
        (stage / "Applications").symlink_to("/Applications")
        (stage / "Read me.txt").write_text(
            "Drag HypeRate ITGmania to Applications, then open it.\n"
            "Python is included. Select ITGmania, then click Install / Update.\n"
            "This build is ad-hoc signed, without Apple notarization.\n"
            "If blocked, use System Settings > Privacy & Security > Open Anyway.\n"
            "https://github.com/HypeRate/itgmania\n", encoding="utf-8")
        artifact = output / f"HypeRate-ITGmania-v{VERSION}-macOS-{arch}.dmg"
        run("hdiutil", "create", "-volname", "HypeRate ITGmania", "-srcfolder", stage,
            "-ov", "-format", "UDZO", artifact)
        executable = app / "Contents/MacOS/HypeRate ITGmania"
        run("codesign", "--verify", "--deep", "--strict", app)
    else:
        appdir = work / "HypeRate.AppDir"
        appdir.mkdir()
        shutil.copytree(binaries / "HypeRate ITGmania", appdir / "app", symlinks=True)
        apprun = appdir / "AppRun"
        apprun.write_text('#!/bin/sh\nHERE="$(dirname -- "$(readlink -f -- "$0")")"\nexec "$HERE/app/HypeRate ITGmania" "$@"\n', encoding="utf-8")
        apprun.chmod(0o755)
        shutil.copy2(work / "hyperate.png", appdir / "hyperate.png")
        (appdir / ".DirIcon").symlink_to("hyperate.png")
        (appdir / "hyperate.desktop").write_text(
            "[Desktop Entry]\nType=Application\nName=HypeRate ITGmania\n"
            "Comment=Install live heart rate in ITGmania and start an OBS pulse band\n"
            "Exec=AppRun\nIcon=hyperate\nCategories=Game;Utility;\nTerminal=false\n", encoding="utf-8")
        tool = work / "appimagetool.AppImage"
        urlretrieve("https://github.com/AppImage/appimagetool/releases/download/1.9.1/appimagetool-x86_64.AppImage", tool)
        if hashlib.sha256(tool.read_bytes()).hexdigest() != "ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0":
            raise ValueError("appimagetool checksum mismatch")
        tool.chmod(0o755)
        artifact = output / f"HypeRate-ITGmania-v{VERSION}-Linux-x86_64.AppImage"
        run(tool, "--appimage-extract-and-run", "--no-appstream", appdir, artifact,
            env={**os.environ, "ARCH":"x86_64"})
        artifact.chmod(0o755)
        executable = artifact
    (output / "build-result.json").write_text(__import__("json").dumps({
        "artifact":str(artifact.resolve()), "executable":str(executable.resolve()), "version":VERSION}), encoding="utf-8")
    print(artifact)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    args = parser.parse_args()
    build(args.output.resolve(), args.work.resolve())

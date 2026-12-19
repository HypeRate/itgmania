"""ITGmania 1.3 data/resource locations shared by the installer and OBS helper."""
import os
from pathlib import Path
import shutil
import sys


def default_data_dir(platform=None, home=None, environ=None):
    platform = platform or sys.platform
    home = Path(home) if home is not None else Path.home()
    env = os.environ if environ is None else environ
    if platform == "darwin":
        return home / "Library/Application Support/ITGmania"
    if platform == "win32":
        return Path(env.get("APPDATA") or home / "AppData/Roaming") / "ITGmania"
    if platform.startswith("linux"):
        return home / ".itgmania"
    raise ValueError("Supported systems: Windows, macOS and Linux")


def game_root(path):
    path = Path(path).expanduser().resolve()
    if path.is_file():
        path = path.parent
        if path.name.lower() == "program":
            path = path.parent
        elif path.name == "MacOS" and path.parent.name == "Contents":
            path = path.parent.parent
    return path


def resources(game):
    return game / "Contents/Resources" if game.suffix.lower() == ".app" else game


def has_theme(root):
    return (root / "Themes/Simply Love/Modules/README.md").is_file()


def portable_data_dir(game):
    # macOS places Portable.ini beside the .app, Windows/Linux in the game root.
    base = game.parent if game.suffix.lower() == ".app" else game
    if any((base / name).is_file() for name in ("Portable.ini", "portable.ini")):
        return base
    return None


def game_candidates():
    candidates = [game_root(sys.executable).parent] if getattr(sys, "frozen", False) else [Path(__file__).resolve().parents[2]]
    if sys.platform == "darwin":
        candidates += [Path("/Applications/ITGmania.app"), Path.home() / "Applications/ITGmania.app"]
    elif sys.platform == "win32":
        candidates += [Path(os.environ[name]) / "ITGmania" for name in
                       ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA") if os.environ.get(name)]
        if os.environ.get("LOCALAPPDATA"):
            candidates.append(Path(os.environ["LOCALAPPDATA"]) / "Programs/ITGmania")
        candidates.append(Path("C:/Games/ITGmania"))
    elif sys.platform.startswith("linux"):
        executable = shutil.which("itgmania")
        if executable:
            candidates.append(Path(executable).resolve().parent)
        candidates += [Path.home() / "itgmania", Path("/opt/itgmania"),
                       Path("/usr/share/itgmania"), Path("/usr/local/share/itgmania")]
    result = []
    for candidate in candidates:
        root = game_root(candidate)
        if root not in result and has_theme(resources(root)):
            result.append(root)
    return result


def ask_path(message):
    try:
        value = input(message + "\n> ").strip().strip('"').strip("'")
    except EOFError:
        value = ""
    if not value:
        raise ValueError("No folder selected. Use --game-dir or --data-dir; see README.md.")
    return Path(value).expanduser()


def resolve_layout(data_dir=None, game_dir=None, *, interactive=False, need_theme=True):
    """Never recursively scan disks or silently choose between detected games."""
    explicit_data = data_dir is not None
    data = Path(data_dir).expanduser().resolve() if explicit_data else default_data_dir().resolve()
    game = game_root(game_dir) if game_dir is not None else None
    if game is None and not (explicit_data and (not need_theme or has_theme(data))):
        candidates = game_candidates()
        if len(candidates) == 1:
            game = candidates[0]
        elif len(candidates) > 1:
            if not interactive:
                raise ValueError("Multiple games found. Select one with --game-dir.")
            print("Detected games:\n" + "\n".join(str(p) for p in candidates))
            game = game_root(ask_path("Enter the game folder to use:"))
        elif not (data / "Save/Preferences.ini").is_file() or (need_theme and not has_theme(data)):
            if not interactive:
                raise ValueError("Game not found. Use --game-dir with the folder containing Themes (or ITGmania.app).")
            game = game_root(ask_path("Enter your ITGmania game folder (contains Themes), or ITGmania.app:"))
    if game is not None:
        if not has_theme(resources(game)):
            raise ValueError("Simply Love with module support not found in the selected game folder.")
        portable = portable_data_dir(game)
        if portable is not None:
            if explicit_data and data != portable.resolve():
                raise ValueError("Portable.ini selects a different data folder. Use the portable folder or omit --data-dir.")
            data = portable.resolve()
    if not (data / "Save/Preferences.ini").is_file():
        if interactive and not explicit_data:
            print("No Save/Preferences.ini found in:", data)
            data = ask_path("Run ITGmania once first. Then enter its data folder (contains Save):").resolve()
        if not (data / "Save/Preferences.ini").is_file():
            raise ValueError("Run ITGmania once first; Save/Preferences.ini is missing. Check --data-dir.")
    if need_theme and not has_theme(data) and (game is None or not has_theme(resources(game))):
        raise ValueError("Simply Love with module support was not found. Check --game-dir.")
    return data, game

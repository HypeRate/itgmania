#!/usr/bin/env python3
"""Graphical HypeRate installer and optional OBS server; frozen for end users."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import webbrowser

try:
    from . import install as installer, itg_paths, stream_server
    from .runtime import VERSION, asset_root
except ImportError:
    import install as installer
    import itg_paths
    import stream_server
    from runtime import VERSION, asset_root


class Service:
    """The UI and frozen self-test use the same install and server operations."""
    def __init__(self):
        self.server = None
        self.thread = None

    def apply(self, action, data, game):
        if installer.running():
            raise ValueError("Close ITGmania before installing or uninstalling.")
        data, game = itg_paths.resolve_layout(data, game, need_theme=action == "install")
        output = StringIO()
        with redirect_stdout(output):
            if action == "install":
                installer.install(data, game)
            elif action == "uninstall":
                installer.uninstall(data)
            else:
                raise ValueError("Unknown action")
        return data, output.getvalue()

    def start_overlay(self, data, game, port=8123):
        if self.server is not None:
            raise ValueError("The OBS pulse band is already running.")
        data, _ = itg_paths.resolve_layout(data, game, need_theme=False)
        root = asset_root()
        stream_server.read_session(data, root / "addon/Modules/HypeRate/config.lua")
        self.server = stream_server.LocalHTTPServer(("127.0.0.1", port), stream_server.handler_for(
            data, root / "addon/Modules/HypeRate/config.lua", root / "stream"))
        self.thread = threading.Thread(target=self.server.serve_forever,
                                       kwargs={"poll_interval":0.1}, daemon=True)
        self.thread.start()
        return f"http://127.0.0.1:{self.server.server_port}"

    def stop_overlay(self):
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
            self.thread.join(timeout=3)
            self.server = self.thread = None


def preferences_path():
    if sys.platform.startswith("linux"):
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    else:
        base = itg_paths.default_data_dir().parent
    return base / "HypeRate-ITGmania/desktop.json"


class Desktop:
    def __init__(self, root, *, preferences=None, discover=True):
        import tkinter as tk
        from tkinter import ttk
        self.tk, self.ttk, self.root = tk, ttk, root
        self.service = Service()
        self.preferences = preferences or preferences_path()
        self.game = tk.StringVar()
        self.data = tk.StringVar(value=str(itg_paths.default_data_dir()))
        self.custom = tk.BooleanVar(value=False)
        self.status = tk.StringVar(value="Start ITGmania once, then close it before installing.")
        self.overlay_url = None
        root.title("HypeRate for ITGmania")
        root.minsize(720, 535)
        root.geometry("800x585")
        root.configure(background="#0b1019")
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TFrame", background="#0b1019")
        style.configure("TLabel", background="#0b1019", foreground="#e5edf8", font=("Arial", 12))
        style.configure("Title.TLabel", font=("Arial", 24, "bold"))
        style.configure("Small.TLabel", font=("Arial", 10), foreground="#a7b6c8")
        style.configure("TButton", padding=(12, 9), font=("Arial", 11))
        style.configure("Accent.TButton", background="#ff087e", foreground="white")
        style.map("Accent.TButton", background=[("active", "#db066c")])
        style.configure("TCheckbutton", background="#0b1019", foreground="#e5edf8", font=("Arial", 11))
        frame = ttk.Frame(root, padding=26)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        ttk.Label(frame, text="HypeRate for ITGmania", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(frame, text="Live heart rate. One ID in-game.", style="Small.TLabel").grid(row=1, column=0, sticky="w", pady=(6, 22))
        ttk.Label(frame, text="ITGmania game folder").grid(row=2, column=0, sticky="w")
        row = ttk.Frame(frame)
        row.grid(row=3, column=0, sticky="ew", pady=(6, 12))
        row.columnconfigure(0, weight=1)
        ttk.Entry(row, textvariable=self.game, font=("Arial", 11)).grid(row=0, column=0, sticky="ew", ipady=5)
        ttk.Button(row, text="Browse…", command=self.browse_game).grid(row=0, column=1, padx=(8, 0))
        ttk.Checkbutton(frame, text="Use a custom data folder", variable=self.custom,
                        command=self.refresh_data).grid(row=4, column=0, sticky="w")
        row = ttk.Frame(frame)
        row.grid(row=5, column=0, sticky="ew", pady=(6, 16))
        row.columnconfigure(0, weight=1)
        self.data_entry = ttk.Entry(row, textvariable=self.data, font=("Arial", 11))
        self.data_entry.grid(row=0, column=0, sticky="ew", ipady=5)
        self.data_button = ttk.Button(row, text="Browse…", command=self.browse_data)
        self.data_button.grid(row=0, column=1, padx=(8, 0))
        row = ttk.Frame(frame)
        row.grid(row=6, column=0, sticky="w", pady=(0, 18))
        ttk.Button(row, text="Install / Update", style="Accent.TButton", command=lambda:self.apply("install")).pack(side="left")
        ttk.Button(row, text="Uninstall", command=lambda:self.apply("uninstall")).pack(side="left", padx=10)
        self.obs_button = ttk.Button(row, text="Start OBS pulse band", command=self.toggle_overlay)
        self.obs_button.pack(side="left")
        ttk.Label(frame, textvariable=self.status, wraplength=710).grid(row=7, column=0, sticky="ew", pady=(0, 12))
        self.log = tk.Text(frame, height=5, wrap="word", background="#141e2b", foreground="#b9c9dc",
                           insertbackground="white", borderwidth=0, font=("Arial", 10), padx=10, pady=10)
        self.log.grid(row=8, column=0, sticky="nsew")
        self.log.configure(state="disabled")
        frame.rowconfigure(8, weight=1)
        footer = ttk.Frame(frame)
        footer.grid(row=9, column=0, sticky="ew", pady=(14, 0))
        ttk.Label(footer, text=f"v{VERSION} · Simply Love module", style="Small.TLabel").pack(side="left")
        ttk.Button(footer, text="Help", command=lambda:webbrowser.open("https://github.com/HypeRate/itgmania#quick-start")).pack(side="right")
        self.game.trace_add("write", lambda *_:self.refresh_data())
        if discover:
            self.restore()
        self.refresh_data()
        root.protocol("WM_DELETE_WINDOW", self.close)

    def restore(self):
        try:
            values = json.loads(self.preferences.read_text(encoding="utf-8"))
            if isinstance(values, dict):
                if isinstance(values.get("game"), str):
                    self.game.set(values["game"])
                if values.get("custom") is True and isinstance(values.get("data"), str):
                    self.custom.set(True)
                    self.data.set(values["data"])
        except (OSError, ValueError):
            pass
        if not self.game.get():
            candidates = itg_paths.game_candidates()
            if len(candidates) == 1:
                self.game.set(str(candidates[0]))
            elif len(candidates) > 1:
                self.status.set("Several ITGmania installations found. Browse to the one you use.")

    def remember(self):
        # Installer locations only; no ID, application key or pulse data.
        try:
            installer.atomic_write(self.preferences, json.dumps({"game":self.game.get(),
                "custom":self.custom.get(), "data":self.data.get()}, indent=2).encode("utf-8"))
        except OSError:
            pass  # A read-only profile must not prevent module installation.

    def refresh_data(self):
        state = "normal" if self.custom.get() else "disabled"
        self.data_entry.configure(state=state)
        self.data_button.configure(state=state)
        if not self.custom.get():
            data = itg_paths.default_data_dir()
            if self.game.get().strip():
                try:
                    data = itg_paths.portable_data_dir(itg_paths.game_root(self.game.get())) or data
                except OSError:
                    pass
            self.data.set(str(data))

    def browse_game(self):
        from tkinter import filedialog
        selected = filedialog.askdirectory(parent=self.root, title="Select ITGmania folder (contains Themes, or ITGmania.app)")
        if selected:
            folder = Path(selected)
            if sys.platform == "darwin" and (folder / "ITGmania.app").is_dir():
                folder /= "ITGmania.app"
            self.game.set(str(folder))

    def browse_data(self):
        from tkinter import filedialog
        selected = filedialog.askdirectory(parent=self.root, title="Select ITGmania data folder (contains Save)")
        if selected:
            self.data.set(selected)

    def locations(self):
        game = Path(self.game.get().strip()).expanduser() if self.game.get().strip() else None
        data = Path(self.data.get().strip()).expanduser() if self.data.get().strip() else None
        if self.custom.get() and data is None:
            raise ValueError("Choose a data folder containing Save/Preferences.ini.")
        if game is None and not self.custom.get():
            raise ValueError("Choose your ITGmania game folder using Browse.")
        return data, game

    def write_log(self, text):
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.insert("1.0", text)
        self.log.configure(state="disabled")

    def apply(self, action, *, dialogs=True):
        from tkinter import messagebox
        if self.service.server is not None:
            self.status.set("Stop the OBS pulse band before installing or uninstalling.")
            return False
        if action == "uninstall" and dialogs and not messagebox.askyesno("Uninstall HypeRate?",
                "Remove the addon from this game? Your ID and layout settings will be kept.", parent=self.root):
            return False
        self.root.configure(cursor="watch")
        self.root.update_idletasks()
        try:
            data, game = self.locations()
            _, log = self.service.apply(action, data, game)
            self.remember()
            self.write_log(log)
            self.status.set("Installed! Start ITGmania. Press F8 for your HypeRate ID; F9 adjusts the display."
                            if action == "install" else "Uninstalled. Your ID and layout settings were kept.")
            return True
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            self.status.set(str(error))
            self.write_log(str(error))
            if dialogs:
                messagebox.showerror("HypeRate", str(error), parent=self.root)
            return False
        finally:
            self.root.configure(cursor="")

    def toggle_overlay(self):
        from tkinter import messagebox
        if self.service.server is not None:
            self.service.stop_overlay()
            self.overlay_url = None
            self.obs_button.configure(text="Start OBS pulse band")
            self.status.set("OBS pulse band stopped.")
            return
        try:
            data, game = self.locations()
            self.overlay_url = self.service.start_overlay(data, game)
            self.remember()
            self.obs_button.configure(text="Stop OBS pulse band")
            self.status.set("OBS pulse band running. Keep this window open while recording or streaming.")
            self.write_log(f"OBS Browser Source: {self.overlay_url}/overlay\nWidth: 1080 · Height: 360\nUses the ID saved in-game.\nClosing this window stops the server.")
            webbrowser.open(self.overlay_url + "/")
        except (OSError, ValueError) as error:
            messagebox.showerror("HypeRate OBS pulse band", str(error), parent=self.root)

    def close(self):
        self.service.stop_overlay()
        self.root.destroy()


def self_test():
    """Exercise the actual frozen GUI/assets/server, only in a temporary game."""
    import tkinter as tk
    from urllib.request import urlopen
    with tempfile.TemporaryDirectory(prefix="HypeRate frozen test ") as temp:
        base = Path(temp)
        game = base / "game"
        (game / "Themes/Simply Love/Modules").mkdir(parents=True)
        (game / "Themes/Simply Love/Modules/README.md").write_text("Fixture", encoding="utf-8")
        (game / "Portable.ini").touch()
        (game / "Save").mkdir()
        original = b"[Options]\r\nHttpAllowHosts=example.org\r\n"
        (game / "Save/Preferences.ini").write_bytes(original)
        settings = b'{"id":"ExampleHR"}'
        (game / "Save/HypeRate.json").write_bytes(settings)
        root = tk.Tk()
        app = Desktop(root, preferences=base / "desktop.json", discover=False)
        root.withdraw()
        app.game.set(str(game))
        root.update()
        try:
            assert app.apply("install", dialogs=False), app.status.get()
            assert app.apply("install", dialogs=False), app.status.get()
            for name in installer.MODULE_FILES:
                assert (game / "Themes/Simply Love" / name).read_bytes() == (asset_root() / "addon" / name).read_bytes()
            url = app.service.start_overlay(game, game, port=0)
            with urlopen(url + "/health", timeout=3) as response:
                assert json.load(response)["version"] == VERSION
            for route in ("/", "/overlay", "/overlay.css", "/overlay.mjs", "/history.mjs", "/client.mjs", "/session"):
                with urlopen(url + route, timeout=3) as response:
                    assert response.status == 200 and response.read()
            app.service.stop_overlay()
            assert app.apply("uninstall", dialogs=False), app.status.get()
            assert (game / "Save/Preferences.ini").read_bytes() == original
            assert (game / "Save/HypeRate.json").read_bytes() == settings
            assert not (game / "Themes/Simply Love/Modules/HypeRate.lua").exists()
        finally:
            app.close()
    return {"ok":True, "version":VERSION, "frozen":bool(getattr(sys, "frozen", False)),
            "checks":["tk-gui", "install", "upgrade", "bundled-lua", "http-assets", "uninstall", "settings-preserved"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="Test a synthetic temporary game; no live data")
    parser.add_argument("--report", type=Path, help="Write the self-test result as JSON")
    args = parser.parse_args()
    if args.self_test:
        try:
            result = self_test()
        except Exception as error:
            result = {"ok":False, "error":str(error), "version":VERSION}
        if args.report:
            args.report.write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 0 if result["ok"] else 1
    import tkinter as tk
    root = tk.Tk()
    Desktop(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

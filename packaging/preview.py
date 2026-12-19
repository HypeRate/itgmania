"""Capture the installer UI on an isolated Linux test display, using example paths."""
from pathlib import Path
import sys
import tempfile
import tkinter as tk
from PIL import ImageGrab

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from desktop import Desktop

destination = Path(sys.argv[1])
destination.parent.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as temp:
    root = tk.Tk()
    app = Desktop(root, preferences=Path(temp) / "desktop.json", discover=False)
    app.game.set("/games/ITGmania")
    app.custom.set(True)
    app.refresh_data()
    app.data.set("/home/player/.itgmania")
    app.status.set("Example folders — choose your own ITGmania installation, then click Install / Update.")
    root.geometry("800x585+40+40")
    root.update()
    root.after(300, root.quit)
    root.mainloop()
    box = (root.winfo_rootx(), root.winfo_rooty(), root.winfo_rootx()+root.winfo_width(),
           root.winfo_rooty()+root.winfo_height())
    ImageGrab.grab(bbox=box).save(destination)
    app.close()

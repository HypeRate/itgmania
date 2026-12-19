"""Locate read-only assets in source checkouts and frozen desktop applications."""
from pathlib import Path
import sys

VERSION = "0.7.1"


def asset_root():
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parents[1]

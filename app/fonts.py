import ctypes
import sys
from typing import Literal
from tkinter import font as tkfont

import customtkinter as ctk

from app.config import FONT_DIR

_family = "Segoe UI"


def register_fonts():
    if not sys.platform.startswith("win"):
        return
    for ttf in FONT_DIR.glob("*.ttf"):
        ctypes.windll.gdi32.AddFontResourceExW(str(ttf), 0x10, 0)


def init_family():
    global _family
    available = set(tkfont.families())
    for candidate in ("Poppins", "Segoe UI", "Helvetica"):
        if candidate in available:
            _family = candidate
            return


def family():
    return _family


def make(size=13, weight: Literal["normal", "bold"] = "normal"):
    return ctk.CTkFont(family=_family, size=size, weight=weight)
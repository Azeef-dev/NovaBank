import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
BIN_DIR = BASE_DIR / "bin"
DATA_DIR = BASE_DIR / "data"
FONT_DIR = BASE_DIR / "assets" / "fonts"

EXE_NAME = "bankcore.exe" if sys.platform.startswith("win") else "bankcore"
COBOL_EXE = BIN_DIR / EXE_NAME

APP_NAME = "NovaBank"
CURRENCY = "PKR"
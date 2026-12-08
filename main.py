import sys
from tkinter import Tk, messagebox

from app.fonts import register_fonts

register_fonts()

from app.cobol_bridge import CobolBridge
from app.config import APP_NAME
from app.main_window import NovaBankApp


def main():
    try:
        bridge = CobolBridge()
    except FileNotFoundError as exc:
        root = Tk()
        root.withdraw()
        messagebox.showerror(APP_NAME, str(exc))
        root.destroy()
        sys.exit(1)

    app = NovaBankApp(bridge)
    app.mainloop()


if __name__ == "__main__":
    main()
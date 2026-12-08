import customtkinter as ctk

from app import fonts, theme


class LabeledEntry(ctk.CTkFrame):
    def __init__(self, master, label, placeholder="", show=None, width=320):
        super().__init__(master, fg_color="transparent")
        ctk.CTkLabel(
            self,
            text=label,
            font=fonts.make(12),
            text_color=theme.MUTED,
            anchor="w",
        ).pack(fill="x")
        self.entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            show=show,
            width=width,
            height=40,
            corner_radius=8,
            border_color=theme.BORDER,
            fg_color="white",
            text_color=theme.TEXT,
            font=fonts.make(13),
        )
        self.entry.pack(fill="x", pady=(4, 0))

    def get(self):
        return self.entry.get().strip()

    def set(self, value):
        self.entry.delete(0, "end")
        self.entry.insert(0, value)

    def clear(self):
        self.entry.delete(0, "end")

    def bind_enter(self, callback):
        self.entry.bind("<Return>", lambda event: callback())


class StatusLabel(ctk.CTkLabel):
    def __init__(self, master, wraplength=320):
        super().__init__(
            master,
            text="",
            font=fonts.make(12),
            wraplength=wraplength,
            justify="left",
            anchor="w",
        )

    def error(self, message):
        self.configure(text=message, text_color=theme.DANGER)

    def success(self, message):
        self.configure(text=message, text_color=theme.SUCCESS)

    def clear(self):
        self.configure(text="")


def primary_button(master, text, command, color=theme.PRIMARY, hover=theme.PRIMARY_HOVER):
    return ctk.CTkButton(
        master,
        text=text,
        command=command,
        height=42,
        corner_radius=8,
        fg_color=color,
        hover_color=hover,
        font=fonts.make(13, "bold"),
    )


def link_button(master, text, command):
    return ctk.CTkButton(
        master,
        text=text,
        command=command,
        height=36,
        corner_radius=8,
        fg_color="transparent",
        hover_color=theme.BG,
        text_color=theme.PRIMARY,
        font=fonts.make(12, "bold"),
    )
import customtkinter as ctk

from app import fonts, theme
from app.cobol_bridge import BridgeError
from app.ui.widgets import LabeledEntry, StatusLabel, link_button, primary_button
from app.validators import validate_account_no, validate_pin


class LoginScreen(ctk.CTkFrame):
    def __init__(self, master, bridge, on_login, on_register, prefill="", message=""):
        super().__init__(master, fg_color=theme.BG)
        self.bridge = bridge
        self.on_login = on_login

        card = ctk.CTkFrame(
            self,
            fg_color=theme.CARD,
            corner_radius=16,
            border_width=1,
            border_color=theme.BORDER,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=48, pady=40)

        ctk.CTkLabel(
            inner,
            text="NovaBank",
            font=fonts.make(32, "bold"),
            text_color=theme.PRIMARY,
        ).pack()
        ctk.CTkLabel(
            inner,
            text="Sign in to your account",
            font=fonts.make(13),
            text_color=theme.MUTED,
        ).pack(pady=(0, 24))

        self.account_field = LabeledEntry(inner, "Account Number", "e.g. 100001")
        self.account_field.pack(fill="x", pady=(0, 14))

        self.pin_field = LabeledEntry(inner, "PIN", show="*")
        self.pin_field.pack(fill="x")

        self.status = StatusLabel(inner)
        self.status.pack(fill="x", pady=(10, 0))

        primary_button(inner, "Login", self._login).pack(fill="x", pady=(14, 6))
        link_button(inner, "Create a new account", on_register).pack(fill="x")

        ctk.CTkLabel(
            inner,
            text="Core banking engine written in COBOL",
            font=fonts.make(11),
            text_color=theme.MUTED,
        ).pack(pady=(18, 0))

        self.account_field.bind_enter(self._login)
        self.pin_field.bind_enter(self._login)

        if prefill:
            self.account_field.set(prefill)
            self.pin_field.entry.focus()
        if message:
            self.status.success(message)

    def _login(self):
        account_no = self.account_field.get()
        pin = self.pin_field.get()

        try:
            validate_account_no(account_no)
            validate_pin(pin)
        except ValueError as exc:
            self.status.error(str(exc))
            return

        try:
            account = self.bridge.login(account_no, pin)
        except BridgeError as exc:
            self.status.error(str(exc))
            return

        self.on_login(account, pin)
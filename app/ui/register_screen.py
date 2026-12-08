import customtkinter as ctk

from app import fonts, theme
from app.cobol_bridge import BridgeError
from app.ui.widgets import LabeledEntry, StatusLabel, link_button, primary_button
from app.validators import parse_amount, validate_name, validate_pin


class RegisterScreen(ctk.CTkFrame):
    def __init__(self, master, bridge, on_created, on_back):
        super().__init__(master, fg_color=theme.BG)
        self.bridge = bridge
        self.on_created = on_created

        card = ctk.CTkFrame(
            self,
            fg_color=theme.CARD,
            corner_radius=16,
            border_width=1,
            border_color=theme.BORDER,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=48, pady=32)

        ctk.CTkLabel(
            inner,
            text="Open an Account",
            font=fonts.make(26, "bold"),
            text_color=theme.PRIMARY,
        ).pack()
        ctk.CTkLabel(
            inner,
            text="It only takes a minute",
            font=fonts.make(13),
            text_color=theme.MUTED,
        ).pack(pady=(0, 20))

        self.name_field = LabeledEntry(inner, "Full Name", "e.g. Ali Khan")
        self.name_field.pack(fill="x", pady=(0, 12))

        self.pin_field = LabeledEntry(inner, "4-digit PIN", show="*")
        self.pin_field.pack(fill="x", pady=(0, 12))

        self.confirm_field = LabeledEntry(inner, "Confirm PIN", show="*")
        self.confirm_field.pack(fill="x", pady=(0, 12))

        self.amount_field = LabeledEntry(inner, "Opening Deposit (optional)", "0.00")
        self.amount_field.pack(fill="x")

        self.status = StatusLabel(inner)
        self.status.pack(fill="x", pady=(10, 0))

        primary_button(inner, "Create Account", self._create).pack(fill="x", pady=(14, 6))
        link_button(inner, "Back to login", on_back).pack(fill="x")

    def _create(self):
        name = self.name_field.get()
        pin = self.pin_field.get()
        confirm = self.confirm_field.get()

        try:
            validate_name(name)
            validate_pin(pin)
            if pin != confirm:
                raise ValueError("PIN and confirm PIN do not match")
            amount = parse_amount(self.amount_field.get(), allow_zero=True)
        except ValueError as exc:
            self.status.error(str(exc))
            return

        try:
            account_no = self.bridge.create_account(name, pin, amount)
        except BridgeError as exc:
            self.status.error(str(exc))
            return

        self.on_created(account_no)
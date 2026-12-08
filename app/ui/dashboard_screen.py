from tkinter import ttk

import customtkinter as ctk

from app import fonts, theme
from app.cobol_bridge import BridgeError
from app.config import CURRENCY
from app.ui.widgets import LabeledEntry, StatusLabel, primary_button
from app.validators import parse_amount, validate_account_no

CREDIT_KINDS = {"OPENING", "DEPOSIT", "TRANSFER-IN"}


class DashboardScreen(ctk.CTkFrame):
    def __init__(self, master, bridge, account, pin, on_logout):
        super().__init__(master, fg_color=theme.BG)
        self.bridge = bridge
        self.account = account
        self.pin = pin
        self.on_logout = on_logout

        self._build_header()

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=32, pady=24)

        self._build_balance_card(body)
        self._build_tabs(body)
        self._set_balance(account.balance)
        self.refresh_history()

    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color=theme.CARD, corner_radius=0, height=68)
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(
            header,
            text="NovaBank",
            font=fonts.make(22, "bold"),
            text_color=theme.PRIMARY,
        ).pack(side="left", padx=32)

        ctk.CTkButton(
            header,
            text="Logout",
            width=90,
            height=36,
            corner_radius=8,
            fg_color=theme.DANGER,
            hover_color=theme.DANGER_HOVER,
            font=fonts.make(12, "bold"),
            command=self.on_logout,
        ).pack(side="right", padx=32)

        ctk.CTkLabel(
            header,
            text=f"{self.account.name}   |   A/C {self.account.number}",
            font=fonts.make(13),
            text_color=theme.TEXT,
        ).pack(side="right", padx=8)

    def _build_balance_card(self, parent):
        card = ctk.CTkFrame(parent, fg_color=theme.PRIMARY, corner_radius=16)
        card.pack(fill="x", pady=(0, 20))

        left = ctk.CTkFrame(card, fg_color="transparent")
        left.pack(side="left", padx=32, pady=24)

        ctk.CTkLabel(
            left,
            text="Available Balance",
            font=fonts.make(13),
            text_color="#BFDBFE",
        ).pack(anchor="w")
        self.balance_label = ctk.CTkLabel(
            left,
            text="",
            font=fonts.make(34, "bold"),
            text_color="white",
        )
        self.balance_label.pack(anchor="w")

        right = ctk.CTkFrame(card, fg_color="transparent")
        right.pack(side="right", padx=32, pady=24)

        ctk.CTkLabel(
            right,
            text="Account Number",
            font=fonts.make(12),
            text_color="#BFDBFE",
        ).pack(anchor="e")
        ctk.CTkLabel(
            right,
            text=self.account.number,
            font=fonts.make(20, "bold"),
            text_color="white",
        ).pack(anchor="e")

    def _build_tabs(self, parent):
        self.tabs = ctk.CTkTabview(
            parent,
            fg_color=theme.CARD,
            corner_radius=16,
            border_width=1,
            border_color=theme.BORDER,
            segmented_button_selected_color=theme.PRIMARY,
            segmented_button_selected_hover_color=theme.PRIMARY_HOVER,
            segmented_button_unselected_color=theme.BORDER,
            segmented_button_unselected_hover_color="#CBD5E1",
            text_color="white",
        )
        self.tabs.pack(fill="both", expand=True)
        try:
            self.tabs._segmented_button.configure(font=fonts.make(13, "bold"))
        except AttributeError:
            pass

        for name in ("Deposit", "Withdraw", "Transfer", "History"):
            self.tabs.add(name)

        (self.deposit_amount,), self.deposit_status = self._make_form(
            self.tabs.tab("Deposit"),
            "Add money to your account",
            [("Amount", "e.g. 5000")],
            "Deposit",
            self._deposit,
            theme.SUCCESS,
            theme.SUCCESS_HOVER,
        )

        (self.withdraw_amount,), self.withdraw_status = self._make_form(
            self.tabs.tab("Withdraw"),
            "Take money out of your account",
            [("Amount", "e.g. 2000")],
            "Withdraw",
            self._withdraw,
            theme.DANGER,
            theme.DANGER_HOVER,
        )

        (self.transfer_to, self.transfer_amount), self.transfer_status = self._make_form(
            self.tabs.tab("Transfer"),
            "Send money to another account",
            [("Receiver Account Number", "e.g. 100002"), ("Amount", "e.g. 1500")],
            "Transfer",
            self._transfer,
            theme.ACCENT,
            theme.ACCENT_HOVER,
        )

        self._build_history_tab(self.tabs.tab("History"))

    def _make_form(self, tab, hint, labels, button_text, command, color, hover):
        wrapper = ctk.CTkFrame(tab, fg_color="transparent")
        wrapper.pack(anchor="nw", padx=20, pady=16)

        ctk.CTkLabel(
            wrapper,
            text=hint,
            font=fonts.make(14, "bold"),
            text_color=theme.TEXT,
        ).pack(anchor="w", pady=(0, 14))

        entries = []
        for label, placeholder in labels:
            field = LabeledEntry(wrapper, label, placeholder, width=380)
            field.pack(fill="x", pady=(0, 12))
            field.bind_enter(command)
            entries.append(field)

        status = StatusLabel(wrapper, wraplength=380)
        status.pack(fill="x")

        primary_button(wrapper, button_text, command, color, hover).pack(fill="x", pady=(8, 0))
        return entries, status

    def _build_history_tab(self, tab):
        top = ctk.CTkFrame(tab, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=(8, 8))

        ctk.CTkLabel(
            top,
            text="Transaction History",
            font=fonts.make(14, "bold"),
            text_color=theme.TEXT,
        ).pack(side="left")
        primary_button(top, "Refresh", self.refresh_history).configure(width=100, height=34)
        refresh = primary_button(top, "Refresh", self.refresh_history)
        refresh.configure(width=100, height=34)
        refresh.pack(side="right")

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Nova.Treeview",
            font=(fonts.family(), 10),
            rowheight=34,
            background="white",
            fieldbackground="white",
            foreground=theme.TEXT,
            borderwidth=0,
        )
        style.configure(
            "Nova.Treeview.Heading",
            font=(fonts.family(), 10, "bold"),
            background=theme.BG,
            foreground=theme.MUTED,
            relief="flat",
        )
        style.map(
            "Nova.Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", theme.TEXT)],
        )

        table_frame = ctk.CTkFrame(tab, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, padx=12, pady=(0, 8))

        columns = ("date", "type", "amount", "balance", "note")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Nova.Treeview",
        )
        headings = {
            "date": ("Date", 160, "w"),
            "type": ("Type", 130, "w"),
            "amount": ("Amount", 120, "e"),
            "balance": ("Balance", 130, "e"),
            "note": ("Note", 200, "w"),
        }
        for key, (title, width, anchor) in headings.items():
            self.tree.heading(key, text=title)
            self.tree.column(key, width=width, anchor=anchor, stretch=(key == "note"))

        self.tree.tag_configure("credit", foreground=theme.SUCCESS)
        self.tree.tag_configure("debit", foreground=theme.DANGER)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _set_balance(self, balance):
        self.balance_label.configure(text=f"{CURRENCY} {balance:,.2f}")

    def refresh_history(self):
        try:
            items = self.bridge.history(self.account.number, self.pin)
        except BridgeError:
            return

        self.tree.delete(*self.tree.get_children())
        for item in items:
            is_credit = item.kind in CREDIT_KINDS
            sign = "+" if is_credit else "-"
            self.tree.insert(
                "",
                "end",
                values=(
                    item.date,
                    item.kind.replace("-", " ").title(),
                    f"{sign}{item.amount:,.2f}",
                    f"{item.balance:,.2f}",
                    item.note,
                ),
                tags=("credit" if is_credit else "debit",),
            )

    def _run(self, status, action, success_message, entries):
        try:
            new_balance = action()
        except ValueError as exc:
            status.error(str(exc))
            return
        except BridgeError as exc:
            status.error(str(exc))
            return

        self._set_balance(new_balance)
        status.success(success_message)
        for entry in entries:
            entry.clear()
        self.refresh_history()

    def _deposit(self):
        self._run(
            self.deposit_status,
            lambda: self.bridge.deposit(
                self.account.number, self.pin, parse_amount(self.deposit_amount.get())
            ),
            "Deposit successful",
            [self.deposit_amount],
        )

    def _withdraw(self):
        self._run(
            self.withdraw_status,
            lambda: self.bridge.withdraw(
                self.account.number, self.pin, parse_amount(self.withdraw_amount.get())
            ),
            "Withdrawal successful",
            [self.withdraw_amount],
        )

    def _transfer(self):
        def action():
            receiver = self.transfer_to.get()
            validate_account_no(receiver)
            amount = parse_amount(self.transfer_amount.get())
            return self.bridge.transfer(self.account.number, self.pin, receiver, amount)

        self._run(
            self.transfer_status,
            action,
            "Transfer successful",
            [self.transfer_to, self.transfer_amount],
        )
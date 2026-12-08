import customtkinter as ctk

from app import fonts, theme
from app.config import APP_NAME
from app.ui.dashboard_screen import DashboardScreen
from app.ui.login_screen import LoginScreen
from app.ui.register_screen import RegisterScreen


class NovaBankApp(ctk.CTk):
    def __init__(self, bridge):
        ctk.set_appearance_mode("light")
        super().__init__()
        fonts.init_family()

        self.bridge = bridge
        self.current = None

        self.title(APP_NAME)
        self.geometry("1000x720")
        self.minsize(920, 660)
        self.configure(fg_color=theme.BG)

        self.show_login()

    def _swap(self, screen):
        if self.current is not None:
            self.current.destroy()
        self.current = screen
        screen.pack(fill="both", expand=True)

    def show_login(self, prefill="", message=""):
        self._swap(
            LoginScreen(
                self,
                self.bridge,
                on_login=self.show_dashboard,
                on_register=self.show_register,
                prefill=prefill,
                message=message,
            )
        )

    def show_register(self):
        self._swap(
            RegisterScreen(
                self,
                self.bridge,
                on_created=self._account_created,
                on_back=self.show_login,
            )
        )

    def show_dashboard(self, account, pin):
        self._swap(
            DashboardScreen(
                self,
                self.bridge,
                account=account,
                pin=pin,
                on_logout=self.show_login,
            )
        )

    def _account_created(self, account_no):
        self.show_login(
            prefill=account_no,
            message=f"Account created. Your account number is {account_no}",
        )
# app/auth/auth_window.py

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QStackedWidget
)

from PyQt6.QtCore import Qt

from app.auth.login_page import LoginPage
from app.auth.signup_page import SignupPage


class AuthWindow(QWidget):

    def __init__(self, on_login_success):
        super().__init__()

        # callback to open main application
        self.on_login_success = on_login_success

        self.setWindowTitle("Judicial Intelligence System")
        self.setMinimumSize(420, 540)

        self.init_ui()

    # ======================================================
    # UI SETUP
    # ======================================================

    def init_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # stacked pages
        self.stack = QStackedWidget()

        # create pages
        self.login_page = LoginPage()
        self.signup_page = SignupPage()

        # add to stack
        self.stack.addWidget(self.login_page)
        self.stack.addWidget(self.signup_page)

        main_layout.addWidget(self.stack)

        # page switching
        self.login_page.signup_clicked.connect(self.show_signup)
        self.signup_page.login_clicked.connect(self.show_login)

        # login success signal
        self.login_page.login_success.connect(self.handle_login_success)

    # ======================================================
    # PAGE NAVIGATION
    # ======================================================

    def show_signup(self):

        # safely clear fields if they exist
        if hasattr(self.signup_page, "name"):
            self.signup_page.name.clear()

        if hasattr(self.signup_page, "email"):
            self.signup_page.email.clear()

        if hasattr(self.signup_page, "mobile"):
            self.signup_page.mobile.clear()

        if hasattr(self.signup_page, "password"):
            self.signup_page.password.clear()

        if hasattr(self.signup_page, "confirm_password"):
            self.signup_page.confirm_password.clear()

        self.stack.setCurrentWidget(self.signup_page)

    # ------------------------------------------------------

    def show_login(self):

        if hasattr(self.login_page, "email"):
            self.login_page.email.clear()

        if hasattr(self.login_page, "password"):
            self.login_page.password.clear()

        if hasattr(self.login_page, "otp_input"):
            self.login_page.otp_input.clear()
            self.login_page.otp_input.hide()

        if hasattr(self.login_page, "verify_btn"):
            self.login_page.verify_btn.hide()

        if hasattr(self.login_page, "login_btn"):
            self.login_page.login_btn.show()

        self.stack.setCurrentWidget(self.login_page)

    # ======================================================
    # LOGIN SUCCESS HANDLER
    # ======================================================

    def handle_login_success(self, user):

        try:
            self.close()
            self.on_login_success(user)
        except Exception as e:
            print("Login success handler error:", e)
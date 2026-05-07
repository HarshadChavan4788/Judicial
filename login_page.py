# app/auth/login_page.py

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QFrame
)

from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QFont

from database.user_service import UserService
import random


class LoginPage(QWidget):

    # signals
    login_success = pyqtSignal(object)
    signup_clicked = pyqtSignal()

    def __init__(self):
        super().__init__()

        self.user_service = UserService()

        self.generated_otp = None
        self.current_user = None

        self.init_ui()

    # ======================================================
    # UI
    # ======================================================

    def init_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # --------------------------------------------------
        # CARD
        # --------------------------------------------------

        card = QFrame()
        card.setFixedWidth(380)

        card.setStyleSheet("""
        QFrame {
            background:white;
            border-radius:14px;
            border:1px solid #e5e7eb;
            padding:30px;
        }
        """)

        layout = QVBoxLayout(card)
        layout.setSpacing(12)

        # --------------------------------------------------
        # TITLE
        # --------------------------------------------------

        title = QLabel("Judicial Intelligence System")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("Login to your account")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color:#6b7280")

        # --------------------------------------------------
        # EMAIL
        # --------------------------------------------------

        self.email = QLineEdit()
        self.email.setPlaceholderText("Email Address")

        # --------------------------------------------------
        # PASSWORD
        # --------------------------------------------------

        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)

        # --------------------------------------------------
        # OTP FIELD
        # --------------------------------------------------

        self.otp_input = QLineEdit()
        self.otp_input.setPlaceholderText("Enter OTP")
        self.otp_input.hide()

        # --------------------------------------------------
        # BUTTONS
        # --------------------------------------------------

        self.login_btn = QPushButton("Login")
        self.verify_btn = QPushButton("Verify OTP")
        signup_btn = QPushButton("Create Account")

        self.verify_btn.hide()

        self.login_btn.clicked.connect(self.login)
        self.verify_btn.clicked.connect(self.verify_otp)
        signup_btn.clicked.connect(self.signup_clicked.emit)

        # --------------------------------------------------
        # LAYOUT
        # --------------------------------------------------

        layout.addWidget(title)
        layout.addWidget(subtitle)

        layout.addSpacing(10)

        layout.addWidget(self.email)
        layout.addWidget(self.password)
        layout.addWidget(self.otp_input)

        layout.addSpacing(10)

        layout.addWidget(self.login_btn)
        layout.addWidget(self.verify_btn)
        layout.addWidget(signup_btn)

        main_layout.addWidget(card)

    # ======================================================
    # LOGIN FUNCTION
    # ======================================================

    def login(self):

        email = self.email.text().strip()
        password = self.password.text().strip()

        if not email or not password:

            QMessageBox.warning(
                self,
                "Error",
                "Please enter email and password"
            )
            return

        try:
            user = self.user_service.login(email, password)
        except Exception as e:
            QMessageBox.warning(
                self,
                "Database Error",
                str(e)
            )
            return

        if not user:

            QMessageBox.warning(
                self,
                "Error",
                "Invalid email or password"
            )
            return

        # ---------------------------------------------
        # GENERATE OTP
        # ---------------------------------------------

        self.generated_otp = str(random.randint(100000, 999999))
        self.current_user = user

        QMessageBox.information(
            self,
            "OTP Verification",
            f"Your OTP is: {self.generated_otp}"
        )

        # show otp field
        self.otp_input.clear()
        self.otp_input.show()

        self.verify_btn.show()
        self.login_btn.hide()

    # ======================================================
    # VERIFY OTP
    # ======================================================

    def verify_otp(self):

        otp = self.otp_input.text().strip()

        if not otp:

            QMessageBox.warning(
                self,
                "Error",
                "Please enter the OTP"
            )
            return

        if otp == self.generated_otp:

            QMessageBox.information(
                self,
                "Success",
                "Login successful"
            )

            # reset otp state
            self.generated_otp = None

            self.login_success.emit(self.current_user)

        else:

            QMessageBox.warning(
                self,
                "Error",
                "Invalid OTP"
            )
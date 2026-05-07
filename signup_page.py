# app/auth/signup_page.py

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QFrame,
    QComboBox,
    QFileDialog,
    QHBoxLayout
)

from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QFont, QPixmap

from database.user_service import UserService


class SignupPage(QWidget):

    login_clicked = pyqtSignal()

    def __init__(self):
        super().__init__()

        self.user_service = UserService()
        self.profile_photo = None

        self.init_ui()

    # ======================================================
    # UI
    # ======================================================

    def init_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setFixedWidth(420)

        card.setStyleSheet("""
        QFrame{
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

        title = QLabel("Create Account")
        title.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("Sign up to access Judicial Intelligence System")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color:#6b7280")

        # --------------------------------------------------
        # PROFILE PHOTO
        # --------------------------------------------------

        photo_layout = QHBoxLayout()

        self.photo_label = QLabel()
        self.photo_label.setFixedSize(70, 70)
        self.photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.photo_label.setStyleSheet(
            "border:1px solid #e5e7eb;border-radius:35px;"
        )
        self.photo_label.setText("👤")

        photo_btn = QPushButton("Upload Photo")
        photo_btn.clicked.connect(self.upload_photo)

        photo_layout.addWidget(self.photo_label)
        photo_layout.addWidget(photo_btn)

        # --------------------------------------------------
        # INPUTS
        # --------------------------------------------------

        self.name = QLineEdit()
        self.name.setPlaceholderText("Full Name")

        self.email = QLineEdit()
        self.email.setPlaceholderText("Email Address")

        self.mobile = QLineEdit()
        self.mobile.setPlaceholderText("Mobile Number")

        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)

        self.confirm_password = QLineEdit()
        self.confirm_password.setPlaceholderText("Confirm Password")
        self.confirm_password.setEchoMode(QLineEdit.EchoMode.Password)

        # --------------------------------------------------
        # ROLE
        # --------------------------------------------------

        self.role = QComboBox()
        self.role.addItems([
            "Student",
            "Lawyer",
            "Judge",
            "Researcher",
            "Other"
        ])

        # --------------------------------------------------
        # BUTTONS
        # --------------------------------------------------

        create_btn = QPushButton("Create Account")
        back_btn = QPushButton("Back to Login")

        create_btn.clicked.connect(self.signup)
        back_btn.clicked.connect(self.login_clicked.emit)

        # --------------------------------------------------
        # LAYOUT
        # --------------------------------------------------

        layout.addWidget(title)
        layout.addWidget(subtitle)

        layout.addSpacing(10)

        layout.addLayout(photo_layout)

        layout.addWidget(self.name)
        layout.addWidget(self.email)
        layout.addWidget(self.mobile)
        layout.addWidget(self.password)
        layout.addWidget(self.confirm_password)
        layout.addWidget(self.role)

        layout.addSpacing(10)

        layout.addWidget(create_btn)
        layout.addWidget(back_btn)

        main_layout.addWidget(card)

    # ======================================================
    # PHOTO UPLOAD
    # ======================================================

    def upload_photo(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Profile Photo",
            "",
            "Images (*.png *.jpg *.jpeg)"
        )

        if not file_path:
            return

        self.profile_photo = file_path

        try:
            pix = QPixmap(file_path)
            pix = pix.scaled(
                70,
                70,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )

            self.photo_label.setPixmap(pix)

        except Exception:
            self.photo_label.setText("👤")

    # ======================================================
    # SIGNUP
    # ======================================================

    def signup(self):

        name = self.name.text().strip()
        email = self.email.text().strip()
        mobile = self.mobile.text().strip()
        password = self.password.text().strip()
        confirm = self.confirm_password.text().strip()
        role = self.role.currentText()

        # ----------------------------------------------
        # VALIDATION
        # ----------------------------------------------

        if not name or not email or not mobile or not password:

            QMessageBox.warning(
                self,
                "Error",
                "Please fill all required fields"
            )
            return

        if "@" not in email:

            QMessageBox.warning(
                self,
                "Error",
                "Invalid email format"
            )
            return

        if len(mobile) < 10:

            QMessageBox.warning(
                self,
                "Error",
                "Invalid mobile number"
            )
            return

        if len(password) < 6:

            QMessageBox.warning(
                self,
                "Error",
                "Password must be at least 6 characters"
            )
            return

        if password != confirm:

            QMessageBox.warning(
                self,
                "Error",
                "Passwords do not match"
            )
            return

        # ----------------------------------------------
        # CREATE USER
        # ----------------------------------------------

        try:

            success = self.user_service.create_user(
                name,
                email,
                mobile,
                password,
                role,
                self.profile_photo
            )

        except Exception as e:

            QMessageBox.warning(
                self,
                "Database Error",
                str(e)
            )
            return

        if success:

            QMessageBox.information(
                self,
                "Success",
                "Account created successfully!"
            )

            self.reset_form()

            self.login_clicked.emit()

        else:

            QMessageBox.warning(
                self,
                "Error",
                "User already exists"
            )

    # ======================================================
    # RESET FORM
    # ======================================================

    def reset_form(self):

        self.name.clear()
        self.email.clear()
        self.mobile.clear()
        self.password.clear()
        self.confirm_password.clear()

        self.role.setCurrentIndex(0)

        self.profile_photo = None
        self.photo_label.setText("👤")
        self.photo_label.setPixmap(QPixmap())
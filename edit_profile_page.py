# app/pages/edit_profile_page.py

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFrame,
    QFileDialog,
    QMessageBox,
    QComboBox
)

from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtCore import Qt

from database.user_service import UserService


class EditProfilePage(QWidget):

    def __init__(self, user=None):
        super().__init__()

        self.user = user
        self.user_service = UserService()

        self.photo_path = None

        self.init_ui()

    # ======================================================
    # UI
    # ======================================================

    def init_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(60, 40, 60, 40)
        main_layout.setSpacing(25)

        # --------------------------------------------------
        # TITLE
        # --------------------------------------------------

        title = QLabel("Edit Profile")
        title.setFont(QFont("Arial", 24, QFont.Weight.Bold))

        subtitle = QLabel(
            "Update your personal information and account settings."
        )
        subtitle.setStyleSheet("color:#6b7280")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # --------------------------------------------------
        # PROFILE CARD
        # --------------------------------------------------

        card = QFrame()

        card.setStyleSheet("""
        QFrame{
            background:white;
            border-radius:16px;
            border:1px solid #e5e7eb;
            padding:25px;
        }
        """)

        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(20)

        # --------------------------------------------------
        # PROFILE PHOTO
        # --------------------------------------------------

        photo_row = QHBoxLayout()

        self.avatar = QLabel()
        self.avatar.setFixedSize(100, 100)

        self.avatar.setStyleSheet("""
        QLabel{
            border-radius:50px;
            border:2px solid #e5e7eb;
        }
        """)

        # Load existing photo safely
        if self.user and len(self.user) > 5 and self.user[5]:

            pix = QPixmap(self.user[5])

            if not pix.isNull():

                pix = pix.scaled(
                    100,
                    100,
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    Qt.TransformationMode.SmoothTransformation
                )

                self.avatar.setPixmap(pix)

        else:

            self.avatar.setText("👤")
            self.avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.avatar.setFont(QFont("Arial", 40))

        photo_buttons = QVBoxLayout()

        upload_btn = QPushButton("Upload Photo")
        upload_btn.clicked.connect(self.upload_photo)

        remove_btn = QPushButton("Remove Photo")
        remove_btn.clicked.connect(self.remove_photo)

        photo_buttons.addWidget(upload_btn)
        photo_buttons.addWidget(remove_btn)

        photo_row.addWidget(self.avatar)
        photo_row.addLayout(photo_buttons)
        photo_row.addStretch()

        card_layout.addLayout(photo_row)

        # --------------------------------------------------
        # FORM
        # --------------------------------------------------

        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)

        # NAME

        name_label = QLabel("Full Name")
        self.name_input = QLineEdit()

        if self.user and len(self.user) > 1:
            self.name_input.setText(self.user[1])

        # EMAIL

        email_label = QLabel("Email Address")
        self.email_input = QLineEdit()

        if self.user and len(self.user) > 2:
            self.email_input.setText(self.user[2])

        self.email_input.setReadOnly(True)

        # MOBILE

        mobile_label = QLabel("Mobile Number")
        self.mobile_input = QLineEdit()

        if self.user and len(self.user) > 3:
            self.mobile_input.setText(str(self.user[3]))

        # ROLE

        role_label = QLabel("User Role")

        self.role_dropdown = QComboBox()

        roles = [
            "Student",
            "Lawyer",
            "Judge",
            "Researcher",
            "Other"
        ]

        self.role_dropdown.addItems(roles)

        if self.user and len(self.user) > 4:

            role_index = self.role_dropdown.findText(self.user[4])

            if role_index >= 0:
                self.role_dropdown.setCurrentIndex(role_index)

        form_layout.addWidget(name_label)
        form_layout.addWidget(self.name_input)

        form_layout.addWidget(email_label)
        form_layout.addWidget(self.email_input)

        form_layout.addWidget(mobile_label)
        form_layout.addWidget(self.mobile_input)

        form_layout.addWidget(role_label)
        form_layout.addWidget(self.role_dropdown)

        card_layout.addLayout(form_layout)

        # --------------------------------------------------
        # BUTTONS
        # --------------------------------------------------

        btn_row = QHBoxLayout()

        save_btn = QPushButton("Save Changes")
        cancel_btn = QPushButton("Cancel")

        save_btn.setStyleSheet("""
        QPushButton{
            background:#2563eb;
            color:white;
            border-radius:8px;
            padding:10px 16px;
        }

        QPushButton:hover{
            background:#1d4ed8;
        }
        """)

        save_btn.clicked.connect(self.save_profile)
        cancel_btn.clicked.connect(self.reset_form)

        btn_row.addStretch()
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(save_btn)

        card_layout.addLayout(btn_row)

        main_layout.addWidget(card)
        main_layout.addStretch()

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

        if file_path:

            self.photo_path = file_path

            pix = QPixmap(file_path)

            if not pix.isNull():

                pix = pix.scaled(
                    100,
                    100,
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    Qt.TransformationMode.SmoothTransformation
                )

                self.avatar.setPixmap(pix)

    # ======================================================
    # REMOVE PHOTO
    # ======================================================

    def remove_photo(self):

        self.photo_path = None

        self.avatar.clear()
        self.avatar.setText("👤")
        self.avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.avatar.setFont(QFont("Arial", 40))

    # ======================================================
    # SAVE PROFILE
    # ======================================================

    def save_profile(self):

        if not self.user:
            return

        user_id = self.user[0]

        name = self.name_input.text().strip()
        mobile = self.mobile_input.text().strip()
        role = self.role_dropdown.currentText()

        if not name or not mobile:

            QMessageBox.warning(
                self,
                "Error",
                "Name and mobile cannot be empty."
            )
            return

        if not mobile.isdigit() or len(mobile) < 10:

            QMessageBox.warning(
                self,
                "Error",
                "Invalid mobile number."
            )
            return

        success = self.user_service.update_profile(
            user_id,
            name,
            mobile,
            role,
            self.photo_path
        )

        if success:

            QMessageBox.information(
                self,
                "Success",
                "Profile updated successfully."
            )

        else:

            QMessageBox.warning(
                self,
                "Error",
                "Failed to update profile."
            )

    # ======================================================
    # RESET FORM
    # ======================================================

    def reset_form(self):

        if not self.user:
            return

        self.name_input.setText(self.user[1] if len(self.user) > 1 else "")
        self.mobile_input.setText(self.user[3] if len(self.user) > 3 else "")
        self.photo_path = None
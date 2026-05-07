# app/pages/profile_page.py

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QPushButton
)

from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtCore import Qt, pyqtSignal


class ProfilePage(QWidget):

    edit_profile_clicked = pyqtSignal()

    def __init__(self, user=None):
        super().__init__()

        self.user = user

        self.init_ui()

    # ======================================================
    # UI
    # ======================================================

    def init_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(25)
        main_layout.setContentsMargins(50, 40, 50, 40)

        # --------------------------------------------------
        # SAFE USER EXTRACTION
        # --------------------------------------------------

        name = "Guest User"
        email = "Not Available"
        mobile = "Not Available"
        role = "Guest"
        photo = None
        verified = 0

        if self.user:

            try:

                if len(self.user) > 1:
                    name = self.user[1]

                if len(self.user) > 2:
                    email = self.user[2]

                if len(self.user) > 3:
                    mobile = self.user[3]

                if len(self.user) > 4:
                    role = self.user[4]

                if len(self.user) > 5:
                    photo = self.user[5]

                if len(self.user) > 6:
                    verified = self.user[6]

            except Exception:
                pass

        # ==================================================
        # PROFILE HEADER
        # ==================================================

        header = QFrame()

        header.setStyleSheet("""
        QFrame{
            background:white;
            border-radius:14px;
            border:1px solid #e5e7eb;
            padding:20px;
        }
        """)

        header_layout = QHBoxLayout(header)

        # --------------------------------------------------
        # PROFILE PHOTO
        # --------------------------------------------------

        avatar = QLabel()
        avatar.setFixedSize(90, 90)

        avatar.setStyleSheet("""
        QLabel{
            border-radius:45px;
            border:2px solid #e5e7eb;
        }
        """)

        if photo:

            try:

                pix = QPixmap(photo)

                if not pix.isNull():

                    pix = pix.scaled(
                        90,
                        90,
                        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                        Qt.TransformationMode.SmoothTransformation
                    )

                    avatar.setPixmap(pix)

            except Exception:
                avatar.setText("👤")

        else:

            avatar.setText("👤")
            avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
            avatar.setFont(QFont("Arial", 35))

        # --------------------------------------------------
        # USER INFO
        # --------------------------------------------------

        info_layout = QVBoxLayout()

        name_label = QLabel(name)
        name_label.setFont(QFont("Arial", 20, QFont.Weight.Bold))

        email_label = QLabel(email)
        email_label.setStyleSheet("color:#6b7280")

        mobile_label = QLabel(f"Mobile: {mobile}")
        mobile_label.setStyleSheet("color:#6b7280")

        role_label = QLabel(f"Role: {role}")
        role_label.setStyleSheet("color:#374151")

        if verified:

            verify_label = QLabel("✔ Account Verified")
            verify_label.setStyleSheet("color:green")

        else:

            verify_label = QLabel("⚠ Not Verified")
            verify_label.setStyleSheet("color:#ef4444")

        info_layout.addWidget(name_label)
        info_layout.addWidget(email_label)
        info_layout.addWidget(mobile_label)
        info_layout.addWidget(role_label)
        info_layout.addWidget(verify_label)

        # --------------------------------------------------
        # EDIT PROFILE BUTTON
        # --------------------------------------------------

        edit_btn = QPushButton("Edit Profile")
        edit_btn.setFixedWidth(130)

        edit_btn.setStyleSheet("""
        QPushButton{
            background:#2563eb;
            color:white;
            border-radius:8px;
            padding:8px 14px;
        }

        QPushButton:hover{
            background:#1d4ed8;
        }
        """)

        edit_btn.clicked.connect(self.edit_profile_clicked.emit)

        # --------------------------------------------------
        # HEADER LAYOUT
        # --------------------------------------------------

        header_layout.addWidget(avatar)
        header_layout.addLayout(info_layout)
        header_layout.addStretch()
        header_layout.addWidget(edit_btn)

        main_layout.addWidget(header)

        # ==================================================
        # ACCOUNT STATISTICS
        # ==================================================

        stats_card = QFrame()

        stats_card.setStyleSheet("""
        QFrame{
            background:white;
            border-radius:14px;
            border:1px solid #e5e7eb;
            padding:20px;
        }
        """)

        stats_layout = QVBoxLayout(stats_card)

        stats_title = QLabel("Account Statistics")
        stats_title.setFont(QFont("Arial", 16, QFont.Weight.Bold))

        stats_text = QLabel(
        """
• Searches performed: 124
• Cases viewed: 67
• Saved cases: 15
• Reports generated: 9
"""
        )

        stats_layout.addWidget(stats_title)
        stats_layout.addWidget(stats_text)

        main_layout.addWidget(stats_card)

        # ==================================================
        # SYSTEM ACCESS
        # ==================================================

        access_card = QFrame()

        access_card.setStyleSheet("""
        QFrame{
            background:white;
            border-radius:14px;
            border:1px solid #e5e7eb;
            padding:20px;
        }
        """)

        access_layout = QVBoxLayout(access_card)

        access_title = QLabel("System Access")
        access_title.setFont(QFont("Arial", 16, QFont.Weight.Bold))

        access_list = QLabel(
        """
✔ AI Semantic Case Search  
✔ Judge Performance Analytics  
✔ Citation Intelligence  
✔ Legal Trend Analysis  
✔ Outcome Prediction Engine  
✔ AI Legal Assistant  
✔ Report Generation
"""
        )

        access_layout.addWidget(access_title)
        access_layout.addWidget(access_list)

        main_layout.addWidget(access_card)

        # ==================================================
        # RECENT ACTIVITY
        # ==================================================

        activity_card = QFrame()

        activity_card.setStyleSheet("""
        QFrame{
            background:white;
            border-radius:14px;
            border:1px solid #e5e7eb;
            padding:20px;
        }
        """)

        activity_layout = QVBoxLayout(activity_card)

        activity_title = QLabel("Recent Activity")
        activity_title.setFont(QFont("Arial", 16, QFont.Weight.Bold))

        activity_text = QLabel(
        """
• Searched: "land acquisition compensation"
• Viewed Case ID: 13245
• Generated Judicial Trend Report
• Used Outcome Prediction Tool
"""
        )

        activity_layout.addWidget(activity_title)
        activity_layout.addWidget(activity_text)

        main_layout.addWidget(activity_card)

        main_layout.addStretch()
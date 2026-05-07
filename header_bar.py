# app/components/header_bar.py

from PyQt6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QLabel,
    QPushButton
)

from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt


class HeaderBar(QWidget):

    def __init__(self, user=None):
        super().__init__()

        self.user = user

        self.setObjectName("header")
        self.setFixedHeight(70)

        self.init_ui()

    # ======================================================
    # UI
    # ======================================================

    def init_ui(self):

        layout = QHBoxLayout(self)
        layout.setContentsMargins(25, 10, 25, 10)
        layout.setSpacing(12)

        # --------------------------------------------------
        # TITLE
        # --------------------------------------------------

        title = QLabel("⚖ Judicial Intelligence System")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))

        layout.addWidget(title)

        # --------------------------------------------------
        # SPACER
        # --------------------------------------------------

        layout.addStretch()

        # --------------------------------------------------
        # NOTIFICATION
        # --------------------------------------------------

        self.notif_btn = QPushButton("🔔")
        self.notif_btn.setFixedWidth(40)
        self.notif_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        layout.addWidget(self.notif_btn)

        # --------------------------------------------------
        # USER LABEL
        # --------------------------------------------------

        if self.user and len(self.user) > 1:
            name = self.user[1]
        else:
            name = "Guest"

        self.user_label = QLabel(f"👤 {name}")
        self.user_label.setFont(QFont("Arial", 11))

        layout.addWidget(self.user_label)

        # ❌ LOGOUT REMOVED
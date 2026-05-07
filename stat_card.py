# app/components/stat_card.py

from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt


class StatCard(QFrame):

    def __init__(self, title, value, icon=None, color="#2563eb"):
        super().__init__()

        self.setObjectName("statCard")
        self.setFixedHeight(120)

        self.setStyleSheet(f"""
        QFrame#statCard {{
            background: white;
            border-radius: 14px;
            border: 1px solid #e5e7eb;
        }}

        QLabel#title {{
            color: #6b7280;
            font-size: 13px;
        }}

        QLabel#value {{
            color: {color};
            font-size: 26px;
            font-weight: bold;
        }}

        QLabel#icon {{
            font-size: 22px;
        }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(4)

        # -------------------------------------------------
        # ICON
        # -------------------------------------------------

        if icon:

            icon_label = QLabel(icon)
            icon_label.setObjectName("icon")
            icon_label.setAlignment(Qt.AlignmentFlag.AlignLeft)

            layout.addWidget(icon_label)

        # -------------------------------------------------
        # TITLE
        # -------------------------------------------------

        title_label = QLabel(str(title))
        title_label.setObjectName("title")

        # -------------------------------------------------
        # VALUE
        # -------------------------------------------------

        value_label = QLabel(str(value))
        value_label.setObjectName("value")

        value_label.setFont(QFont("Arial", 26, QFont.Weight.Bold))

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        layout.addStretch()
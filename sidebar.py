# app/components/sidebar.py

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class Sidebar(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("sidebar")
        self.setFixedWidth(240)

        self.buttons = []

        self.init_ui()

    # ======================================================
    # UI
    # ======================================================

    def init_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 20, 15, 20)
        layout.setSpacing(8)

        # --------------------------------------------------
        # TITLE
        # --------------------------------------------------

        title = QLabel("⚖ Judicial AI")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color:black")

        layout.addWidget(title)

        layout.addSpacing(10)

        # --------------------------------------------------
        # MAIN
        # --------------------------------------------------

        layout.addWidget(self.section("MAIN"))

        self.dashboard = self.btn("📊 Dashboard")
        self.search = self.btn("🔎 Smart Search")
        self.judge = self.btn("⚖ Judge Analytics")
        self.citation = self.btn("📚 Citation Intelligence")
        self.trend = self.btn("📈 Trend Analysis")
        self.predict = self.btn("🧠 Case Simulator")

        for b in [
            self.dashboard,
            self.search,
            self.judge,
            self.citation,
            self.trend,
            self.predict
        ]:
            layout.addWidget(b)

        # --------------------------------------------------
        # TOOLS
        # --------------------------------------------------

        layout.addSpacing(15)
        layout.addWidget(self.section("TOOLS"))

        # ❌ REMOVED SAVED CASES COMPLETELY

        self.bookmarks = self.btn("⭐ Bookmarks")
        self.reports = self.btn("📑 Reports")
        self.chatbot = self.btn("🤖 AI Assistant")

        for b in [
            self.bookmarks,
            self.reports,
            self.chatbot
        ]:
            layout.addWidget(b)

        # --------------------------------------------------
        # ACCOUNT
        # --------------------------------------------------

        layout.addSpacing(15)
        layout.addWidget(self.section("ACCOUNT"))

        self.profile = self.btn("👤 Profile")
        self.settings = self.btn("⚙ Settings")
        self.about = self.btn("ℹ About")

        for b in [self.profile, self.settings, self.about]:
            layout.addWidget(b)

        layout.addStretch()

    # ======================================================
    # BUTTON
    # ======================================================

    def btn(self, text):

        b = QPushButton(text)

        b.setCursor(Qt.CursorShape.PointingHandCursor)
        b.setMinimumHeight(38)
        b.setCheckable(True)

        b.setStyleSheet("""
            QPushButton {
                color: white;
                text-align: left;
                padding-left: 10px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #374151;
            }
            QPushButton:checked {
                background-color: #2563eb;
                font-weight: bold;
            }
        """)

        b.clicked.connect(lambda: self.set_active(b))

        self.buttons.append(b)

        return b

    # ======================================================
    # ACTIVE BUTTON
    # ======================================================

    def set_active(self, active_btn):

        for btn in self.buttons:
            btn.setChecked(False)

        active_btn.setChecked(True)

    # ======================================================
    # SECTION LABEL
    # ======================================================

    def section(self, text):

        label = QLabel(text)

        label.setStyleSheet("""
            color:#9ca3af;
            font-size:11px;
            margin-top:10px;
        """)

        return label
import os
import subprocess
import platform

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame,
    QScrollArea, QMessageBox
)

from PyQt6.QtGui import QFont

from services.db_service import DBService
from app.dialogs.case_dialog import CaseDialog


class BookmarksPage(QWidget):

    def __init__(self):
        super().__init__()

        self.db = DBService()

        self.init_ui()
        self.load_bookmarks()

    # ======================================
    # UI SETUP
    # ======================================
    def init_ui(self):

        layout = QVBoxLayout(self)

        title = QLabel("⭐ Bookmarked Cases")
        title.setFont(QFont("Helvetica", 18, QFont.Weight.Bold))
        layout.addWidget(title)

        # SCROLL AREA
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)

        self.container = QWidget()
        self.results_layout = QVBoxLayout(self.container)
        self.results_layout.setSpacing(15)

        self.scroll.setWidget(self.container)
        layout.addWidget(self.scroll)

    # ======================================
    # LOAD BOOKMARKS
    # ======================================
    def load_bookmarks(self):

        self.clear_layout()

        rows = self.db.get_bookmarks()

        if not rows:
            label = QLabel("📭 No bookmarks yet.\nSave cases from Search page.")
            label.setStyleSheet("color:#6b7280; font-size:14px;")
            self.results_layout.addWidget(label)
            return

        for row in rows:

            case_id = row.get("case_id") or row.get("id")

            case = {
                "case_id": case_id,
                "case_title": f"{row.get('petitioner', 'Unknown')} vs {row.get('respondent', 'Unknown')}",
                "summary": row.get("summary"),
                "pdf_path": row.get("pdf_path"),
                "year": row.get("year") or "Unknown",
                "outcome": row.get("outcome") or "Unknown",
                "judges": row.get("judges") or "Not Available",
                "court": row.get("court") or "Unknown"
            }

            self.results_layout.addWidget(self.create_card(case))

        self.results_layout.addStretch()

    # ======================================
    # CLEAR UI
    # ======================================
    def clear_layout(self):

        while self.results_layout.count():
            item = self.results_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    # ======================================
    # CREATE CARD
    # ======================================
    def create_card(self, case):

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: white;
                border-radius: 12px;
                border: 1px solid #e5e7eb;
                padding: 15px;
            }
        """)

        layout = QVBoxLayout(card)
        layout.setSpacing(8)

        # TITLE
        title = QLabel(case.get("case_title", "Unknown Case"))
        title.setFont(QFont("Helvetica", 14, QFont.Weight.Bold))
        title.setWordWrap(True)

        # META
        meta = QLabel(
            f"📅 Year: {case['year']}   |   ⚖ Outcome: {case['outcome']}   |   🏛 Court: {case['court']}"
        )
        meta.setStyleSheet("color:#2563eb; font-size:12px;")

        # JUDGES
        judges = QLabel(f"👨‍⚖ Judges: {case['judges']}")
        judges.setWordWrap(True)

        # SUMMARY
        summary_text = case.get("summary") or "No summary available"

        if len(summary_text) > 300:
            summary_text = summary_text[:300] + "..."

        summary = QLabel(summary_text)
        summary.setWordWrap(True)
        summary.setStyleSheet("color:#374151")

        # BUTTONS
        btn_layout = QHBoxLayout()

        view_btn = QPushButton("👁 View")
        pdf_btn = QPushButton("📂 Open PDF")
        remove_btn = QPushButton("❌ Remove")

        view_btn.clicked.connect(lambda: self.open_case(case))
        pdf_btn.clicked.connect(lambda: self.open_pdf(case))
        remove_btn.clicked.connect(lambda: self.remove_bookmark(case))

        btn_layout.addWidget(view_btn)
        btn_layout.addWidget(pdf_btn)
        btn_layout.addWidget(remove_btn)

        # ADD
        layout.addWidget(title)
        layout.addWidget(meta)
        layout.addWidget(judges)
        layout.addWidget(summary)
        layout.addLayout(btn_layout)

        return card

    # ======================================
    # OPEN CASE
    # ======================================
    def open_case(self, case):

        case_id = case.get("case_id")

        if not case_id:
            QMessageBox.warning(self, "Error", "Invalid case")
            return

        dialog = CaseDialog(case_id)
        dialog.exec()

    # ======================================
    # OPEN PDF (CROSS PLATFORM)
    # ======================================
    def open_pdf(self, case):

        path = case.get("pdf_path")

        if not path:
            QMessageBox.warning(self, "Error", "No PDF available")
            return

        full_path = os.path.abspath(path)

        if not os.path.exists(full_path):
            QMessageBox.warning(self, "Error", f"PDF not found:\n{full_path}")
            return

        try:
            system = platform.system()

            if system == "Darwin":
                subprocess.run(["open", full_path])
            elif system == "Windows":
                os.startfile(full_path)
            else:
                subprocess.run(["xdg-open", full_path])

        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    # ======================================
    # REMOVE BOOKMARK
    # ======================================
    def remove_bookmark(self, case):

        case_id = case.get("case_id")

        if not case_id:
            QMessageBox.warning(self, "Error", "Invalid case")
            return

        success = self.db.remove_bookmark(case_id)

        if success:
            QMessageBox.information(self, "Removed", "Bookmark removed")
            self.load_bookmarks()
        else:
            QMessageBox.warning(self, "Error", "Failed to remove bookmark")
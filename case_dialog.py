import webbrowser
import os

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel,
    QPushButton, QTextEdit, QHBoxLayout,
    QMessageBox, QScrollArea, QWidget
)
from PyQt6.QtGui import QFont

from services.db_service import DBService


class CaseDialog(QDialog):

    def __init__(self, case_id):
        super().__init__()

        self.case_id = case_id
        self.db = DBService()

        self.setWindowTitle("Case Details")
        self.setMinimumSize(950, 700)

        self.init_ui()

    # ======================================
    def init_ui(self):

        main_layout = QVBoxLayout(self)

        # 🔥 Scroll container
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        container = QWidget()
        layout = QVBoxLayout(container)

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

        # ======================================
        # FETCH CASE
        # ======================================
        case = self.db.fetch_one("""
            SELECT year, outcome, judges, full_text, pdf_path, ai_summary
            FROM cases WHERE id = ?
        """, (self.case_id,))

        if not case:
            layout.addWidget(QLabel("Case not found"))
            return

        # ======================================
        # SAFE DATA
        # ======================================
        year = case.get("year") or "Unknown"
        outcome = case.get("outcome") or "Unknown"
        judges = case.get("judges") or "Unknown"
        text = case.get("full_text") or "No text available"
        pdf_path = case.get("pdf_path")
        ai_summary = case.get("ai_summary")

        # ======================================
        # 🔥 CLEAN SUMMARY (FINAL FIX)
        # ======================================
        def is_bad_summary(text):
            if not text:
                return True

            text = str(text).lower()

            bad_patterns = [
                "ai error",
                "quota",
                "resource_exhausted",
                "429",
                "⚠",
                "service busy"
            ]

            return any(p in text for p in bad_patterns)

        def get_clean_summary(summary):

            if not summary or is_bad_summary(summary):
                return "⚠ AI summary not available"

            return summary.strip()

        clean_summary = get_clean_summary(ai_summary)

        # ======================================
        # TITLE
        # ======================================
        title = QLabel(f"📄 Case ID: {self.case_id}")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))

        # ======================================
        # META INFO
        # ======================================
        info = QLabel(
            f"Year: {year} | Outcome: {outcome} | Judges: {judges}"
        )
        info.setStyleSheet("color:#374151; font-size:13px;")

        # ======================================
        # SUMMARY SECTION
        # ======================================
        summary_label = QLabel("🧠 AI Summary")
        summary_label.setFont(QFont("Arial", 13, QFont.Weight.Bold))

        summary_box = QTextEdit()
        summary_box.setReadOnly(True)
        summary_box.setMaximumHeight(150)
        summary_box.setPlainText(clean_summary)

        summary_box.setStyleSheet("""
            QTextEdit {
                background:#f9fafb;
                border:1px solid #e5e7eb;
                border-radius:8px;
                padding:10px;
                font-size:13px;
            }
        """)

        # ======================================
        # FULL TEXT SECTION
        # ======================================
        text_label = QLabel("📜 Full Judgment")
        text_label.setFont(QFont("Arial", 13, QFont.Weight.Bold))

        text_box = QTextEdit()
        text_box.setReadOnly(True)
        text_box.setPlainText(text)

        text_box.setStyleSheet("""
            QTextEdit {
                background:white;
                border:1px solid #e5e7eb;
                border-radius:8px;
                padding:10px;
                font-size:13px;
            }
        """)

        # ======================================
        # BUTTONS
        # ======================================
        btn_layout = QHBoxLayout()

        open_btn = QPushButton("📂 Open PDF")
        close_btn = QPushButton("Close")

        open_btn.clicked.connect(lambda: self.open_pdf(pdf_path))
        close_btn.clicked.connect(self.close)

        btn_layout.addWidget(open_btn)
        btn_layout.addWidget(close_btn)

        # ======================================
        # ADD TO LAYOUT
        # ======================================
        layout.addWidget(title)
        layout.addWidget(info)
        layout.addSpacing(10)

        layout.addWidget(summary_label)
        layout.addWidget(summary_box)

        layout.addSpacing(10)

        layout.addWidget(text_label)
        layout.addWidget(text_box)

        layout.addSpacing(10)
        layout.addLayout(btn_layout)

    # ======================================
    # OPEN PDF
    # ======================================
    def open_pdf(self, path):

        if not path:
            QMessageBox.warning(self, "Error", "No PDF available")
            return

        full_path = os.path.abspath(path)

        if os.path.exists(full_path):
            try:
                webbrowser.open(full_path)
            except Exception:
                QMessageBox.warning(self, "Error", "Could not open PDF")
        else:
            QMessageBox.warning(self, "Error", "PDF file not found")
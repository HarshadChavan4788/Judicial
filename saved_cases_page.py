import os
import subprocess
import shutil

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QFrame,
    QPushButton, QHBoxLayout, QMessageBox,
    QScrollArea
)

from PyQt6.QtGui import QFont

from services.db_service import DBService
from app.dialogs.case_dialog import CaseDialog


class SavedCasesPage(QWidget):

    def __init__(self):
        super().__init__()

        self.db = DBService()
        self.cases = []

        self.init_ui()
        self.load_cases()

    # ======================================
    def init_ui(self):

        layout = QVBoxLayout(self)

        title = QLabel("📁 Saved Cases")
        title.setFont(QFont("Helvetica", 18, QFont.Weight.Bold))
        layout.addWidget(title)

        # SCROLL AREA
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)

        self.container = QWidget()
        self.results_layout = QVBoxLayout(self.container)

        self.scroll.setWidget(self.container)
        layout.addWidget(self.scroll)

    # ======================================
    def load_cases(self):

        self.clear_layout()

        try:
            self.cases = self.db.fetch_all("""
                SELECT 
                    c.id,
                    c.case_number,
                    c.year,
                    c.outcome,
                    c.court,
                    c.judges,
                    c.ai_summary,
                    c.pdf_path
                FROM bookmarks b
                JOIN cases c ON b.case_id = c.id
                ORDER BY b.id DESC
            """)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return

        if not self.cases:
            empty = QLabel("📭 No saved cases yet")
            empty.setStyleSheet("color: gray; font-size: 14px;")
            self.results_layout.addWidget(empty)
            return

        for case in self.cases:
            self.results_layout.addWidget(self.create_card(case))

        self.results_layout.addStretch()

    # ======================================
    def clear_layout(self):

        while self.results_layout.count():
            item = self.results_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    # ======================================
    def create_card(self, case):

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: white;
                border-radius: 12px;
                border: 1px solid #ddd;
                padding: 15px;
            }
        """)

        layout = QVBoxLayout(card)

        # TITLE
        title_text = case.get("case_number") or "Case"
        title = QLabel(title_text)
        title.setFont(QFont("Arial", 13, QFont.Weight.Bold))
        title.setWordWrap(True)

        # META
        meta = QLabel(
            f"Year: {case.get('year', 'N/A')} | "
            f"Outcome: {case.get('outcome', 'N/A')} | "
            f"Court: {case.get('court', 'Unknown')}"
        )
        meta.setStyleSheet("color:#2563eb")

        # JUDGES
        judges = QLabel(f"Judges: {case.get('judges', 'Unknown')}")
        judges.setWordWrap(True)

        # SUMMARY
        summary = case.get("ai_summary") or "No summary available"
        summary_label = QLabel(summary[:300] + "..." if len(summary) > 300 else summary)
        summary_label.setWordWrap(True)

        # BUTTONS
        btn_layout = QHBoxLayout()

        view_btn = QPushButton("View")
        pdf_btn = QPushButton("Open PDF")
        remove_btn = QPushButton("Remove")

        view_btn.clicked.connect(lambda: self.open_case(case))
        pdf_btn.clicked.connect(lambda: self.open_pdf(case))
        remove_btn.clicked.connect(lambda: self.remove_case(case))

        btn_layout.addWidget(view_btn)
        btn_layout.addWidget(pdf_btn)
        btn_layout.addWidget(remove_btn)

        # ADD
        layout.addWidget(title)
        layout.addWidget(meta)
        layout.addWidget(judges)
        layout.addWidget(summary_label)
        layout.addLayout(btn_layout)

        return card

    # ======================================
    def remove_case(self, case):

        # 🔥 FIX: support both id & case_id
        case_id = case.get("case_id") or case.get("id")

        if not case_id:
            QMessageBox.warning(self, "Error", "Invalid case")
            return

        confirm = QMessageBox.question(
            self,
            "Confirm",
            "Remove this case from saved?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if confirm != QMessageBox.StandardButton.Yes:
            return

        try:
            self.db.execute(
                "DELETE FROM bookmarks WHERE case_id = ?",
                (case_id,)
            )

            QMessageBox.information(self, "Removed", "Case removed successfully")

            self.load_cases()  # 🔥 refresh UI

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    # ======================================
    def open_case(self, case):

        case_id = case.get("case_id") or case.get("id")

        if not case_id:
            QMessageBox.warning(self, "Error", "Invalid case ID")
            return

        dialog = CaseDialog(case_id)
        dialog.exec()

    # ======================================
    def open_pdf(self, case):

        path = case.get("pdf_path")

        if not path:
            QMessageBox.warning(self, "Error", "No PDF available")
            return

        full_path = os.path.abspath(path)

        if os.path.exists(full_path):
            subprocess.run(["open", full_path])
        else:
            QMessageBox.warning(self, "Error", "File not found")
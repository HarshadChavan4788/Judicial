import os
import shutil
import subprocess

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit,
    QFrame, QScrollArea, QMessageBox,
    QComboBox
)

from PyQt6.QtGui import QFont

from nlp.embedding_engine import EmbeddingEngine
from app.dialogs.case_dialog import CaseDialog
from services.db_service import DBService


class SearchPage(QWidget):

    def __init__(self):
        super().__init__()

        self.engine = EmbeddingEngine()
        self.db = DBService()
        self.results = []

        self.init_ui()

    # ======================================
    def init_ui(self):

        layout = QVBoxLayout(self)

        title = QLabel("⚖️ AI Semantic Case Search")
        title.setFont(QFont("Helvetica", 20, QFont.Weight.Bold))
        layout.addWidget(title)

        # SEARCH BAR
        search_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search legal cases...")
        self.search_input.returnPressed.connect(self.perform_search)

        search_btn = QPushButton("Search")
        search_btn.clicked.connect(self.perform_search)

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(search_btn)

        layout.addLayout(search_layout)

        # FILTERS
        filter_layout = QHBoxLayout()

        self.year_filter = QComboBox()
        self.year_filter.addItem("All Years")
        for y in range(2020, 2026):
            self.year_filter.addItem(str(y))

        self.outcome_filter = QComboBox()
        self.outcome_filter.addItems([
            "All Outcomes",
            "Allowed",
            "Dismissed",
            "Partially Allowed"
        ])

        self.sort_filter = QComboBox()
        self.sort_filter.addItems([
            "Most Relevant",
            "Latest"
        ])

        filter_layout.addWidget(self.year_filter)
        filter_layout.addWidget(self.outcome_filter)
        filter_layout.addWidget(self.sort_filter)

        layout.addLayout(filter_layout)

        # RESULTS AREA
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)

        self.container = QWidget()
        self.results_layout = QVBoxLayout(self.container)

        self.scroll.setWidget(self.container)
        layout.addWidget(self.scroll)

    # ======================================
    def perform_search(self):

        query = self.search_input.text().strip()

        if not query:
            QMessageBox.warning(self, "Input Required", "Enter search query")
            return

        year = self.year_filter.currentText()
        outcome = self.outcome_filter.currentText()

        # 🔥 FIX: Proper year handling
        if year == "All Years":
            year = None
        else:
            try:
                year = int(year)   # ✅ FIXED HERE
            except:
                year = None

        if outcome == "All Outcomes":
            outcome = None

        # Loading
        self.clear_layout()
        loading = QLabel("🔍 Searching...")
        loading.setStyleSheet("color: gray; font-size: 14px;")
        self.results_layout.addWidget(loading)

        try:
            self.results = self.engine.search(query, year=year, outcome=outcome)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return

        # SORT
        if self.sort_filter.currentText() == "Latest":
            self.results.sort(
                key=lambda x: int(x.get("year") or 0),
                reverse=True
            )

        self.display_results()

    # ======================================
    def clear_layout(self):

        while self.results_layout.count():
            item = self.results_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    # ======================================
    def display_results(self):

        self.clear_layout()

        if not self.results:
            empty = QLabel("❌ No results found")
            empty.setStyleSheet("color: gray; font-size: 14px;")
            self.results_layout.addWidget(empty)
            return

        for case in self.results:
            try:
                self.results_layout.addWidget(self.create_card(case))
            except Exception as e:
                print(f"⚠ Skipped case: {e}")

        self.results_layout.addStretch()

    # ======================================
    def is_bad_summary(self, text):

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

    # ======================================
    def get_clean_summary(self, case):

        ai_summary = case.get("ai_summary")

        if ai_summary and not self.is_bad_summary(ai_summary):
            return ai_summary.strip()

        return None

    # ======================================
    def truncate_text(self, text, limit=300):

        if not text:
            return ""

        text = text.strip()

        if len(text) <= limit:
            return text

        return text[:limit].rsplit(" ", 1)[0] + "..."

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

        title_text = case.get("case_title") or case.get("case_number") or "Case"

        title = QLabel(title_text)
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title.setWordWrap(True)

        meta = QLabel(
            f"Year: {case.get('year', 'N/A')} | "
            f"Outcome: {case.get('outcome', 'N/A')} | "
            f"Court: {case.get('court', 'Unknown')}"
        )
        meta.setStyleSheet("color: #2563eb")

        score_label = QLabel("")
        score = case.get("score")
        if score:
            try:
                score_label.setText(f"Match Score: {round(float(score), 2)}%")
            except:
                pass

        judges = QLabel(f"Judges: {case.get('judges', 'Unknown')}")
        judges.setWordWrap(True)

        btn_layout = QHBoxLayout()

        view_btn = QPushButton("View")
        pdf_btn = QPushButton("PDF")
        download_btn = QPushButton("Download")
        bookmark_btn = QPushButton("Save")

        view_btn.clicked.connect(lambda: self.open_case(case))
        pdf_btn.clicked.connect(lambda: self.open_pdf(case))
        download_btn.clicked.connect(lambda: self.download_pdf(case))
        bookmark_btn.clicked.connect(lambda: self.save_bookmark(case))

        btn_layout.addWidget(view_btn)
        btn_layout.addWidget(pdf_btn)
        btn_layout.addWidget(download_btn)
        btn_layout.addWidget(bookmark_btn)

        layout.addWidget(title)
        layout.addWidget(meta)
        layout.addWidget(score_label)
        layout.addWidget(judges)

        # SUMMARY only if exists
        summary_text = self.get_clean_summary(case)
        if summary_text:
            summary = QLabel(self.truncate_text(summary_text))
            summary.setWordWrap(True)
            summary.setStyleSheet("color:#374151; font-size:12px;")
            layout.addWidget(summary)

        layout.addLayout(btn_layout)

        return card

    # ======================================
    def open_case(self, case):

        case_id = case.get("case_id")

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

    # ======================================
    def download_pdf(self, case):

        src = case.get("pdf_path")

        if not src:
            QMessageBox.warning(self, "Error", "No PDF available")
            return

        full_src = os.path.abspath(src)

        if not os.path.exists(full_src):
            QMessageBox.warning(self, "Error", "File not found")
            return

        os.makedirs("downloads", exist_ok=True)

        dest = os.path.join("downloads", os.path.basename(full_src))

        try:
            shutil.copy(full_src, dest)
            QMessageBox.information(self, "Downloaded", dest)
        except:
            QMessageBox.warning(self, "Error", "Download failed")

    # ======================================
    def save_bookmark(self, case):

        case_id = case.get("case_id")

        if not case_id:
            QMessageBox.warning(self, "Error", "Invalid case")
            return

        success = self.db.add_bookmark(case_id)

        if success:
            QMessageBox.information(self, "Saved", "Bookmarked successfully")
        else:
            QMessageBox.information(self, "Info", "Already bookmarked")
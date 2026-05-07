from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QMessageBox,
    QComboBox
)

import pandas as pd
import os
import subprocess
import sys
from datetime import datetime

from services.db_service import DBService
from services.ai_service import AIService
from config import GEMINI_API_KEY


class ReportsPage(QWidget):

    def __init__(self):
        super().__init__()

        self.db = DBService()

        # 🔥 INIT AI
        self.ai = AIService(GEMINI_API_KEY)

        self.init_ui()

    # ======================================================
    # UI
    # ======================================================

    def init_ui(self):

        layout = QVBoxLayout(self)

        title = QLabel("Reports & Data Export")
        title.setStyleSheet("font-size:18px; font-weight:600;")

        self.year_filter = QComboBox()
        self.year_filter.addItem("All Years")
        for y in range(2020, 2026):
            self.year_filter.addItem(str(y))

        export_csv = QPushButton("Export Case Data (CSV)")
        export_csv.setMinimumHeight(40)
        export_csv.clicked.connect(self.export_cases)

        export_bookmarks = QPushButton("Export Bookmarked Cases")
        export_bookmarks.setMinimumHeight(40)
        export_bookmarks.clicked.connect(self.export_bookmarks)

        layout.addWidget(title)
        layout.addWidget(self.year_filter)
        layout.addWidget(export_csv)
        layout.addWidget(export_bookmarks)
        layout.addStretch()

    # ======================================================
    # OPEN FILE
    # ======================================================

    def open_file(self, path):

        try:
            if sys.platform == "darwin":
                subprocess.run(["open", path])
            elif sys.platform == "win32":
                os.startfile(path)
            else:
                subprocess.run(["xdg-open", path])
        except Exception as e:
            QMessageBox.warning(self, "Open Failed", str(e))

    # ======================================================
    # EXPORT CASE DATA WITH AI 🔥
    # ======================================================

    def export_cases(self):

        try:

            year_filter = self.year_filter.currentText()

            query = """
                SELECT
                    id,
                    case_number,
                    year,
                    judgment_date,
                    judges,
                    petitioner,
                    respondent,
                    outcome,
                    disposal_time,
                    full_text
                FROM cases
                WHERE case_number IS NOT NULL
            """

            params = ()

            if year_filter != "All Years":
                query += " AND year = ?"
                params = (year_filter,)

            rows = self.db.fetch_all(query, params)

            if not rows:
                QMessageBox.warning(self, "No Data", "No case data found.")
                return

            clean_data = []

            # 🔥 LIMIT AI CALLS (VERY IMPORTANT)
            MAX_AI = 50

            for i, row in enumerate(rows):

                id_ = row.get("id")
                year = row.get("year")
                judgment_date = row.get("judgment_date")
                judges = row.get("judges") or "Unknown"
                petitioner = row.get("petitioner") or "Unknown"
                respondent = row.get("respondent") or "Unknown"
                outcome = row.get("outcome") or "Unknown"
                disposal_time = row.get("disposal_time")
                text = row.get("full_text")

                case_title = f"{petitioner} vs {respondent}"

                # 🔥 AI SUMMARY (LIMITED)
                if i < MAX_AI:
                    summary = self.ai.summarize_case(text)
                else:
                    summary = "Skipped (limit for performance)"

                clean_data.append([
                    id_,
                    case_title,
                    year,
                    judgment_date,
                    judges,
                    outcome,
                    summary
                ])

            df = pd.DataFrame(clean_data, columns=[
                "Case ID",
                "Case Title",
                "Year",
                "Judgment Date",
                "Judges",
                "Outcome",
                "AI Summary"
            ])

            os.makedirs("exports", exist_ok=True)

            file_path = f"exports/case_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

            df.to_csv(file_path, index=False)

            self.open_file(file_path)

            QMessageBox.information(
                self,
                "Success",
                f"Exported with AI summaries!\n\n{file_path}"
            )

        except Exception as e:
            QMessageBox.critical(self, "Export Failed", str(e))

    # ======================================================
    # EXPORT BOOKMARKS (OPTIONAL AI)
    # ======================================================

    def export_bookmarks(self):

        try:

            rows = self.db.fetch_all("""
                SELECT 
                    c.id,
                    c.petitioner,
                    c.respondent,
                    c.year,
                    c.outcome,
                    c.full_text
                FROM bookmarks b
                JOIN cases c ON b.case_id = c.id
            """)

            if not rows:
                QMessageBox.warning(self, "No Data", "No bookmarks found.")
                return

            data = []

            for i, row in enumerate(rows):

                case_id = row.get("id")
                petitioner = row.get("petitioner") or "Unknown"
                respondent = row.get("respondent") or "Unknown"
                year = row.get("year")
                outcome = row.get("outcome") or "Unknown"
                text = row.get("full_text")

                case_title = f"{petitioner} vs {respondent}"

                # optional AI (limit 20)
                if i < 20:
                    summary = self.ai.summarize_case(text)
                else:
                    summary = ""

                data.append([
                    case_id,
                    case_title,
                    year,
                    outcome,
                    summary
                ])

            df = pd.DataFrame(data, columns=[
                "Case ID",
                "Case Title",
                "Year",
                "Outcome",
                "AI Summary"
            ])

            os.makedirs("exports", exist_ok=True)

            file_path = f"exports/bookmarks_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

            df.to_csv(file_path, index=False)

            self.open_file(file_path)

            QMessageBox.information(
                self,
                "Success",
                f"Bookmarks exported with AI summaries!\n\n{file_path}"
            )

        except Exception as e:
            QMessageBox.critical(self, "Export Failed", str(e))
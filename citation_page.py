from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem,
    QHeaderView
)

from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt

from services.db_service import DBService


class CitationPage(QWidget):

    def __init__(self):
        super().__init__()

        self.db = DBService()
        self.init_ui()

    # =====================================================
    # UI
    # =====================================================
    def init_ui(self):

        layout = QVBoxLayout(self)

        title = QLabel("📊 Citation Intelligence Dashboard")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        layout.addWidget(title)

        # TABLE
        self.table = QTableWidget()
        self.table.setColumnCount(4)

        self.table.setHorizontalHeaderLabels([
            "Citation (Case)",
            "In Degree",
            "PageRank",
            "Impact Level"
        ])

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)

        layout.addWidget(self.table)

        self.load_data()

    # =====================================================
    # LOAD DATA
    # =====================================================
    def load_data(self):

        rows = self.db.get_citation_metrics()

        if not rows:
            self.show_empty()
            return

        self.table.setRowCount(len(rows))

        for i, row in enumerate(rows):

            citation = row.get("citation", "Unknown")
            in_degree = row.get("in_degree", 0)
            pagerank = round(row.get("pagerank", 0), 5)

            impact = self.get_impact_label(in_degree)

            data = [citation, in_degree, pagerank, impact]

            for j, val in enumerate(data):

                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                # 🔥 COLOR HIGHLIGHT
                if j == 3:  # impact column
                    self.apply_color(item, impact)

                self.table.setItem(i, j, item)

        self.table.resizeRowsToContents()

    # =====================================================
    # IMPACT LOGIC
    # =====================================================
    def get_impact_label(self, in_degree):

        if in_degree > 50:
            return "🔥 High Impact"
        elif in_degree > 20:
            return "⚡ Medium Impact"
        else:
            return "Low Impact"

    # =====================================================
    # COLORING (🔥 UI BOOST)
    # =====================================================
    def apply_color(self, item, impact):

        if "High" in impact:
            item.setForeground(QColor("#16a34a"))  # green
        elif "Medium" in impact:
            item.setForeground(QColor("#f59e0b"))  # yellow
        else:
            item.setForeground(QColor("#ef4444"))  # red

    # =====================================================
    # EMPTY STATE
    # =====================================================
    def show_empty(self):

        self.table.setRowCount(1)
        self.table.setColumnCount(1)
        self.table.setHorizontalHeaderLabels(["Info"])

        item = QTableWidgetItem(
            "No citation data available.\n\n👉 Run citation analyzer first."
        )

        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

        self.table.setItem(0, 0, item)
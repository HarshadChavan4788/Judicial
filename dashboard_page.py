from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QGridLayout,
    QFrame
)

from PyQt6.QtGui import QFont, QPainter
from PyQt6.QtCore import Qt

from PyQt6.QtCharts import (
    QChart, QChartView,
    QPieSeries,
    QBarSeries, QBarSet, QBarCategoryAxis, QValueAxis
)

from app.components.stat_card import StatCard
from services.db_service import DBService


class DashboardPage(QWidget):

    def __init__(self, stats):
        super().__init__()

        self.db = DBService()
        self.stats = stats if stats else self.db.get_stats()

        self.init_ui()

    # =====================================================
    # UI
    # =====================================================
    def init_ui(self):

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(40, 30, 40, 30)
        self.layout.setSpacing(25)

        # TITLE
        title = QLabel("AI-Powered Judicial Intelligence Platform")
        title.setFont(QFont("Arial", 24, QFont.Weight.Bold))

        subtitle = QLabel(
            "Legal analytics dashboard with AI-driven insights, trends and statistics."
        )
        subtitle.setStyleSheet("color:#6b7280")

        self.layout.addWidget(title)
        self.layout.addWidget(subtitle)

        # ==============================
        # STAT CARDS
        # ==============================
        self.grid = QGridLayout()
        self.grid.setSpacing(20)
        self.layout.addLayout(self.grid)

        # ==============================
        # CHART AREA
        # ==============================
        self.chart_layout = QGridLayout()
        self.chart_layout.setSpacing(25)
        self.layout.addLayout(self.chart_layout)

        # ==============================
        # OVERVIEW
        # ==============================
        overview = QFrame()
        overview.setStyleSheet("""
            QFrame {
                background:white;
                padding:20px;
                border-radius:12px;
                border:1px solid #e5e7eb;
            }
        """)

        ov_layout = QVBoxLayout(overview)

        ov_title = QLabel("System Overview")
        ov_title.setFont(QFont("Arial", 14, QFont.Weight.Bold))

        text = QLabel(
            "This system uses AI, NLP, and machine learning to analyze judicial data. "
            "It enables semantic search, case analytics, citation intelligence, and outcome prediction."
        )
        text.setWordWrap(True)

        ov_layout.addWidget(ov_title)
        ov_layout.addWidget(text)

        self.layout.addWidget(overview)

        self.layout.addStretch()

        self.load_dashboard()

    # =====================================================
    # LOAD DASHBOARD
    # =====================================================
    def load_dashboard(self):

        self.clear_layout(self.grid)
        self.clear_layout(self.chart_layout)

        stats = self.db.get_stats()

        total = stats.get("total", 0)
        allowed = stats.get("allowed", 0)
        dismissed = stats.get("dismissed", 0)
        partial = self.get_partial_count()

        # STAT CARDS
        self.grid.addWidget(StatCard("Total Cases", total, "", "#2563eb"), 0, 0)
        self.grid.addWidget(StatCard("Allowed", allowed, "", "#16a34a"), 0, 1)
        self.grid.addWidget(StatCard("Dismissed", dismissed, "", "#dc2626"), 0, 2)
        self.grid.addWidget(StatCard("Partial", partial, "", "#f59e0b"), 0, 3)

        # CHARTS
        pie = self.create_pie_chart(allowed, dismissed, partial)
        bar = self.create_bar_chart()

        pie.setMinimumHeight(350)
        bar.setMinimumHeight(350)

        self.chart_layout.addWidget(pie, 0, 0)
        self.chart_layout.addWidget(bar, 0, 1)

    # =====================================================
    # PIE CHART
    # =====================================================
    def create_pie_chart(self, allowed, dismissed, partial):

        total = allowed + dismissed + partial or 1

        series = QPieSeries()

        series.append(f"Allowed ({int(allowed/total*100)}%)", allowed)
        series.append(f"Dismissed ({int(dismissed/total*100)}%)", dismissed)
        series.append(f"Partial ({int(partial/total*100)}%)", partial)

        chart = QChart()
        chart.addSeries(series)
        chart.setTitle("Case Outcome Distribution")

        chart_view = QChartView(chart)
        chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)

        return chart_view

    # =====================================================
    # BAR CHART
    # =====================================================
    def create_bar_chart(self):

        rows = self.db.fetch_all("""
            SELECT year, COUNT(*) as count 
            FROM cases 
            GROUP BY year 
            ORDER BY year
        """)

        years = []
        counts = []

        for row in rows:
            years.append(str(row.get("year", "Unknown")))
            counts.append(row.get("count", 0))

        bar_set = QBarSet("Cases")

        for c in counts:
            bar_set.append(c)

        series = QBarSeries()
        series.append(bar_set)

        chart = QChart()
        chart.addSeries(series)
        chart.setTitle("Cases per Year")

        axis_x = QBarCategoryAxis()
        axis_x.append(years)

        axis_y = QValueAxis()
        axis_y.setLabelFormat("%d")

        chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
        chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)

        series.attachAxis(axis_x)
        series.attachAxis(axis_y)

        chart_view = QChartView(chart)
        chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)

        return chart_view

    # =====================================================
    # PARTIAL COUNT
    # =====================================================
    def get_partial_count(self):

        row = self.db.fetch_one("""
            SELECT COUNT(*) as count 
            FROM cases 
            WHERE outcome = 'Partially Allowed'
        """)

        return row["count"] if row else 0

    # =====================================================
    # CLEAR LAYOUT
    # =====================================================
    def clear_layout(self, layout):

        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    # =====================================================
    # CLEANUP
    # =====================================================
    def closeEvent(self, event):

        try:
            self.db.close()
        except:
            pass

        super().closeEvent(event)
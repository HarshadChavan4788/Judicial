# app/pages/trend_page.py

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtGui import QFont

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

from analytics.trend_analysis import TrendAnalysis


class TrendPage(QWidget):

    def __init__(self):
        super().__init__()

        try:
            plt.style.use("seaborn-v0_8")
        except Exception:
            pass

        self.analysis = TrendAnalysis()

        self.init_ui()

    # ======================================================
    # UI
    # ======================================================

    def init_ui(self):

        layout = QVBoxLayout(self)

        layout.setSpacing(30)
        layout.setContentsMargins(60, 40, 60, 40)

        title = QLabel("Judicial Trend Intelligence Dashboard")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))

        layout.addWidget(title)

        # ======================================
        # YEAR WISE CASES
        # ======================================

        try:

            df_year = self.analysis.year_wise_case_count()

            if not df_year.empty:

                fig1 = Figure(figsize=(7, 4))
                canvas1 = FigureCanvas(fig1)

                ax1 = fig1.add_subplot(111)

                ax1.plot(
                    df_year["year"],
                    df_year["total"],
                    marker="o",
                    color="#0f2a44"
                )

                ax1.set_title("Year-wise Case Volume")
                ax1.set_xlabel("Year")
                ax1.set_ylabel("Cases")

                layout.addWidget(canvas1)

        except Exception:
            layout.addWidget(QLabel("Year-wise trend unavailable."))

        # ======================================
        # MONTH WISE CASES
        # ======================================

        try:

            df_month = self.analysis.month_wise_case_count()

            if not df_month.empty:

                fig2 = Figure(figsize=(7, 4))
                canvas2 = FigureCanvas(fig2)

                ax2 = fig2.add_subplot(111)

                ax2.plot(
                    df_month["year_month"],
                    df_month["total"],
                    marker="o",
                    color="#2563eb"
                )

                ax2.set_title("Month-wise Case Volume")
                ax2.set_xlabel("Month")
                ax2.set_ylabel("Cases")

                ax2.tick_params(axis="x", rotation=45)

                layout.addWidget(canvas2)

        except Exception:
            layout.addWidget(QLabel("Monthly trend unavailable."))

        # ======================================
        # OUTCOME DISTRIBUTION
        # ======================================

        try:

            df_outcome = self.analysis.outcome_distribution()

            if not df_outcome.empty:

                fig3 = Figure(figsize=(7, 4))
                canvas3 = FigureCanvas(fig3)

                ax3 = fig3.add_subplot(111)

                pivot = df_outcome.pivot(
                    index="year",
                    columns="outcome",
                    values="total"
                )

                pivot.fillna(0, inplace=True)

                pivot.plot(
                    kind="bar",
                    stacked=True,
                    ax=ax3
                )

                ax3.set_title("Outcome Distribution by Year")

                layout.addWidget(canvas3)

        except Exception:
            layout.addWidget(QLabel("Outcome distribution unavailable."))

        # ======================================
        # CLUSTER DISTRIBUTION
        # ======================================

        try:

            df_cluster = self.analysis.cluster_distribution()

            if not df_cluster.empty:

                fig4 = Figure(figsize=(7, 4))
                canvas4 = FigureCanvas(fig4)

                ax4 = fig4.add_subplot(111)

                ax4.bar(
                    df_cluster["cluster_id"],
                    df_cluster["total"],
                    color="#d4af37"
                )

                ax4.set_title("Case Cluster Distribution")

                layout.addWidget(canvas4)

        except Exception:
            layout.addWidget(QLabel("Cluster distribution unavailable."))

        # ======================================
        # GROWTH INSIGHT
        # ======================================

        growth = QLabel()
        growth.setFont(QFont("Segoe UI", 12))

        try:

            df_year = self.analysis.year_wise_case_count()

            if len(df_year) >= 2:

                first = df_year["total"].iloc[0]
                last = df_year["total"].iloc[-1]

                change = ((last - first) / first) * 100 if first else 0

                growth.setText(
                    f"📈 Overall Case Growth: {change:.2f}%"
                )

            else:

                growth.setText("📈 Growth data unavailable.")

        except Exception:

            growth.setText("📈 Growth data unavailable.")

        layout.addWidget(growth)

        layout.addStretch()
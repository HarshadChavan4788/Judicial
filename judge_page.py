from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QScrollArea,
    QFrame,
    QProgressBar,
    QComboBox,
    QHBoxLayout
)

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from ml.judge_analytics import JudgeAnalytics


class JudgePage(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.analytics = JudgeAnalytics()
        self.all_judges = []

        self.init_ui()

    # =====================================================
    # UI
    # =====================================================
    def init_ui(self):

        main_layout = QVBoxLayout(self)

        # TITLE
        title = QLabel("👨‍⚖ Judge Analytics & Ranking")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        main_layout.addWidget(title)

        # -------------------------------------------------
        # FILTER BAR
        # -------------------------------------------------
        filter_layout = QHBoxLayout()

        self.specialization_filter = QComboBox()
        self.specialization_filter.addItem("All Specializations")
        self.specialization_filter.currentTextChanged.connect(self.apply_filter)

        filter_layout.addWidget(QLabel("Filter by Specialization:"))
        filter_layout.addWidget(self.specialization_filter)

        main_layout.addLayout(filter_layout)

        # -------------------------------------------------
        # SCROLL AREA
        # -------------------------------------------------
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)

        self.container = QWidget()
        self.cards_layout = QVBoxLayout(self.container)
        self.cards_layout.setSpacing(20)

        self.scroll.setWidget(self.container)
        main_layout.addWidget(self.scroll)

        # LOAD DATA
        self.load_data()

    # =====================================================
    # LOAD DATA
    # =====================================================
    def load_data(self):

        self.clear_cards()

        try:
            self.all_judges = self.analytics.compute_ranked_statistics()
        except Exception as e:
            self.show_error(str(e))
            return

        if not self.all_judges:
            self.show_empty()
            return

        self.populate_filters()
        self.display_judges(self.all_judges)

    # =====================================================
    # FILTER HANDLING
    # =====================================================
    def populate_filters(self):

        self.specialization_filter.blockSignals(True)
        self.specialization_filter.clear()
        self.specialization_filter.addItem("All Specializations")

        specializations = set()

        for judge in self.all_judges:
            spec = judge.get("cluster")
            if spec is not None:
                specializations.add(str(spec))

        for spec in sorted(specializations):
            self.specialization_filter.addItem(spec)

        self.specialization_filter.blockSignals(False)

    def apply_filter(self):

        selected = self.specialization_filter.currentText()

        if selected == "All Specializations":
            self.display_judges(self.all_judges)
            return

        filtered = [
            j for j in self.all_judges
            if str(j.get("cluster")) == selected
        ]

        self.display_judges(filtered)

    # =====================================================
    # DISPLAY
    # =====================================================
    def display_judges(self, judge_data):

        self.clear_cards()

        if not judge_data:
            self.show_empty()
            return

        for rank, judge in enumerate(judge_data, start=1):
            self.cards_layout.addWidget(self.create_card(rank, judge))

        self.cards_layout.addStretch()

    # =====================================================
    # CARD UI (IMPROVED)
    # =====================================================
    def create_card(self, rank, judge):

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
                border: 1px solid #e5e7eb;
                padding: 20px;
            }
        """)

        layout = QVBoxLayout(card)

        # NAME
        name = judge.get("name", "Unknown")
        name_label = QLabel(f"#{rank} 👨‍⚖ {name}")
        name_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))

        # STATS
        total = judge.get("total", 0)
        allowed = judge.get("allowed", 0)
        dismissed = judge.get("dismissed", 0)

        allowed_rate = judge.get("allowed_rate", 0)
        dismissed_rate = judge.get("dismissed_rate", 0)

        specialization = judge.get("cluster", "Unknown")

        stats_label = QLabel(
            f"Total Cases: {total}\n"
            f"Allowed: {allowed} ({allowed_rate}%)\n"
            f"Dismissed: {dismissed} ({dismissed_rate}%)\n"
            f"Specialization: {specialization}"
        )
        stats_label.setStyleSheet("color:#374151")

        # PROGRESS BAR
        progress = QProgressBar()
        safe_rate = max(0, min(int(allowed_rate), 100))

        progress.setValue(safe_rate)
        progress.setFormat(f"Win Rate: {safe_rate}%")

        # 🔥 COLOR BASED ON PERFORMANCE
        color = "#10b981" if safe_rate > 60 else "#f59e0b" if safe_rate > 40 else "#ef4444"

        progress.setStyleSheet(f"""
            QProgressBar {{
                background-color: #f3f4f6;
                border-radius: 6px;
                height: 18px;
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 6px;
            }}
        """)

        # ADD
        layout.addWidget(name_label)
        layout.addWidget(progress)
        layout.addWidget(stats_label)

        return card

    # =====================================================
    # HELPERS
    # =====================================================
    def clear_cards(self):

        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def show_error(self, msg):

        label = QLabel(f"❌ Error:\n{msg}")
        label.setStyleSheet("color:red")
        self.cards_layout.addWidget(label)

    def show_empty(self):

        label = QLabel("No judge analytics data available.")
        label.setStyleSheet("color:#6b7280")
        self.cards_layout.addWidget(label)
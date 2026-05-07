from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QTextEdit,
    QPushButton,
    QProgressBar,
    QMessageBox,
    QHBoxLayout
)

from PyQt6.QtGui import QFont, QPainter
from PyQt6.QtCore import Qt

from PyQt6.QtCharts import (
    QChart, QChartView,
    QPieSeries
)

from ml.intelligence_engine import IntelligenceEngine


class PredictPage(QWidget):

    def __init__(self):
        super().__init__()

        self.engine = IntelligenceEngine()

        self.init_ui()

    # ======================================================
    # UI
    # ======================================================

    def init_ui(self):

        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(20)

        # TITLE
        title = QLabel("⚖ Case Outcome Intelligence Simulator")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        self.layout.addWidget(title)

        subtitle = QLabel(
            "Enter case background and receive AI probability analysis."
        )
        subtitle.setStyleSheet("color: gray")
        self.layout.addWidget(subtitle)

        # INPUT
        self.text_input = QTextEdit()
        self.text_input.setMinimumHeight(250)
        self.layout.addWidget(self.text_input)

        # BUTTONS
        btn_layout = QHBoxLayout()

        predict_btn = QPushButton("Predict Outcome")
        predict_btn.setMinimumHeight(40)
        predict_btn.clicked.connect(self.predict)

        clear_btn = QPushButton("Clear")
        clear_btn.clicked.connect(self.clear_all)

        btn_layout.addWidget(predict_btn)
        btn_layout.addWidget(clear_btn)

        self.layout.addLayout(btn_layout)

        # CATEGORY
        self.category_label = QLabel("")
        self.category_label.setFont(QFont("Arial", 12))
        self.layout.addWidget(self.category_label)

        # CONFIDENCE
        self.confidence_label = QLabel("")
        self.layout.addWidget(self.confidence_label)

        self.confidence_bar = QProgressBar()
        self.confidence_bar.setTextVisible(False)
        self.layout.addWidget(self.confidence_bar)

        # OUTCOME BARS
        self.outcome_labels = {}
        self.outcome_bars = {}

        for outcome in ["Allowed", "Dismissed", "Partially Allowed"]:

            label = QLabel(f"{outcome}: 0%")

            bar = QProgressBar()
            bar.setTextVisible(False)

            self.layout.addWidget(label)
            self.layout.addWidget(bar)

            self.outcome_labels[outcome] = label
            self.outcome_bars[outcome] = bar

        # PIE CHART 🔥
        self.chart_view = None

    # ======================================================
    # PREDICT
    # ======================================================

    def predict(self):

        text = self.text_input.toPlainText().strip()

        if not text:
            QMessageBox.warning(self, "Input Required", "Enter case details")
            return

        try:
            result = self.engine.analyze(text)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return

        # SAFE DATA
        legal = result.get("legal_category", "Unknown")
        confidence = result.get("confidence", 0)
        level = result.get("confidence_level", "Low")
        probs = result.get("outcome_probabilities", {})

        # CATEGORY
        self.category_label.setText(f"⚖ Category: {legal}")

        # CONFIDENCE
        percent = int(confidence * 100)
        self.confidence_label.setText(f"Confidence: {percent}% ({level})")
        self.confidence_bar.setValue(percent)

        # OUTCOME BARS
        for outcome in self.outcome_labels:
            prob = probs.get(outcome, 0)
            p = int(prob * 100)

            self.outcome_labels[outcome].setText(f"{outcome}: {p}%")
            self.outcome_bars[outcome].setValue(p)

        # PIE CHART
        self.show_pie_chart(probs)

    # ======================================================
    # PIE CHART 🔥
    # ======================================================

    def show_pie_chart(self, probs):

        if self.chart_view:
            self.layout.removeWidget(self.chart_view)
            self.chart_view.deleteLater()

        series = QPieSeries()

        for outcome, prob in probs.items():
            series.append(outcome, prob * 100)

        chart = QChart()
        chart.addSeries(series)
        chart.setTitle("Outcome Probability Distribution")

        self.chart_view = QChartView(chart)
        self.chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)

        self.layout.addWidget(self.chart_view)

    # ======================================================
    # CLEAR
    # ======================================================

    def clear_all(self):

        self.text_input.clear()
        self.category_label.setText("")
        self.confidence_label.setText("")
        self.confidence_bar.setValue(0)

        for outcome in self.outcome_labels:
            self.outcome_labels[outcome].setText(f"{outcome}: 0%")
            self.outcome_bars[outcome].setValue(0)

        if self.chart_view:
            self.layout.removeWidget(self.chart_view)
            self.chart_view.deleteLater()
            self.chart_view = None
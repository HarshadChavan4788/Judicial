# app/pages/about_page.py

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QFrame
)

from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt


class AboutPage(QWidget):

    def __init__(self):
        super().__init__()
        self.init_ui()

    # =====================================================
    # UI
    # =====================================================

    def init_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(25)
        main_layout.setContentsMargins(50, 40, 50, 40)

        # -------------------------------------------------
        # TITLE
        # -------------------------------------------------

        title = QLabel("About Judicial Intelligence System")
        title.setFont(QFont("Arial", 24, QFont.Weight.Bold))

        subtitle = QLabel(
            "AI-Powered Legal Analytics Platform for Intelligent Case Research "
            "and Judicial Data Mining."
        )
        subtitle.setStyleSheet("color:#6b7280")
        subtitle.setWordWrap(True)

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # -------------------------------------------------
        # SYSTEM OVERVIEW
        # -------------------------------------------------

        overview = self.create_card(
            "System Overview",
            """
The Judicial Intelligence System is an advanced AI-driven legal analytics
platform designed to assist legal professionals in exploring case law,
analyzing judicial behavior, and predicting legal outcomes.

The system integrates Artificial Intelligence, Machine Learning,
Natural Language Processing, and Data Mining to transform
traditional legal research into an intelligent analytical workflow.
"""
        )

        main_layout.addWidget(overview)

        # -------------------------------------------------
        # TECHNOLOGIES USED
        # -------------------------------------------------

        tech = self.create_card(
            "Technologies Used",
            """
• PyQt6 – Desktop Application Framework  
• FAISS – High-performance vector similarity search  
• Sentence Transformers – Semantic embedding generation  
• Machine Learning – Outcome prediction models  
• SQLite – Lightweight relational database  
• Python – Core development language
"""
        )

        main_layout.addWidget(tech)

        # -------------------------------------------------
        # SYSTEM ARCHITECTURE
        # -------------------------------------------------

        architecture = self.create_card(
            "AI System Architecture",
            """
1. Case data stored in SQLite database
2. Legal text converted to embeddings using Sentence Transformers
3. Embeddings indexed using FAISS vector database
4. Weighted intelligence scoring applied:
   • Semantic Similarity (70%)
   • Judge Influence Score (20%)
   • Recency Boost (10%)
5. Intelligent ranked results displayed in UI
"""
        )

        main_layout.addWidget(architecture)

        # -------------------------------------------------
        # KEY INNOVATIONS
        # -------------------------------------------------

        innovations = self.create_card(
            "Key Innovations",
            """
• AI Semantic Legal Search
• Hybrid Intelligence Scoring Model
• Judge Performance Analytics
• Citation Network Analysis
• Judicial Trend Visualization
• Machine Learning Outcome Prediction
"""
        )

        main_layout.addWidget(innovations)

        # -------------------------------------------------
        # DEVELOPERS
        # -------------------------------------------------

        developers = self.create_card(
            "Development Team",
            """
Developed by: Data Mavericks

Project Domain: Legal Artificial Intelligence

Focus Areas:
• Legal Data Mining
• AI-based Judicial Analytics
• Predictive Legal Intelligence
"""
        )

        main_layout.addWidget(developers)

        # -------------------------------------------------
        # VERSION
        # -------------------------------------------------

        version = QLabel("System Version: 1.0.0")
        version.setStyleSheet("color:#9ca3af")
        version.setAlignment(Qt.AlignmentFlag.AlignLeft)

        main_layout.addWidget(version)
        main_layout.addStretch()

    # =====================================================
    # CARD COMPONENT
    # =====================================================

    def create_card(self, title, text):

        card = QFrame()

        card.setStyleSheet("""
        QFrame{
            background:white;
            border-radius:14px;
            border:1px solid #e5e7eb;
            padding:18px;
        }
        """)

        layout = QVBoxLayout(card)
        layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))

        text_label = QLabel(text.strip())
        text_label.setWordWrap(True)
        text_label.setAlignment(Qt.AlignmentFlag.AlignTop)

        layout.addWidget(title_label)
        layout.addWidget(text_label)

        return card
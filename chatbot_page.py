# app/pages/chatbot_page.py

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QTextEdit,
    QLineEdit,
    QPushButton,
    QHBoxLayout
)

from google import genai
import os

from nlp.embedding_engine import EmbeddingEngine


# ==========================================
# GEMINI CLIENT
# ==========================================

API_KEY = os.getenv("GEMINI_API_KEY")

client = None
if API_KEY:
    client = genai.Client(api_key=API_KEY)


class ChatbotPage(QWidget):

    def __init__(self):
        super().__init__()

        self.engine = EmbeddingEngine()

        self.init_ui()

    # ==========================================
    # UI SETUP
    # ==========================================

    def init_ui(self):

        layout = QVBoxLayout(self)

        self.chat = QTextEdit()
        self.chat.setReadOnly(True)

        self.chat.setStyleSheet("""
        QTextEdit{
            background:white;
            border:1px solid #e5e7eb;
            border-radius:10px;
            padding:10px;
            font-size:13px;
        }
        """)

        self.input = QLineEdit()
        self.input.setPlaceholderText("Ask a legal question...")

        send = QPushButton("Send")

        send.clicked.connect(self.ask)
        self.input.returnPressed.connect(self.ask)

        row = QHBoxLayout()
        row.addWidget(self.input)
        row.addWidget(send)

        layout.addWidget(self.chat)
        layout.addLayout(row)

    # ==========================================
    # FORMAT AI TEXT
    # ==========================================

    def format_ai_text(self, text):

        if not text:
            return "No response generated."

        text = text.replace("**", "")
        text = text.replace("##", "")
        text = text.replace("###", "")

        text = text.replace("\n\n", "<br><br>")
        text = text.replace("\n", "<br>")

        return text

    # ==========================================
    # MAIN CHAT FUNCTION
    # ==========================================

    def ask(self):

        query = self.input.text().strip()

        if not query:
            return

        self.chat.append(f"<b>You:</b> {query}")
        self.input.clear()

        # ======================================
        # STEP 1 — AI GENERATED RESPONSE
        # ======================================

        ai_text = ""

        if client is None:
            ai_text = "AI service not configured."
        else:

            try:

                prompt = f"""
You are an AI legal assistant specializing in Indian law.

Answer clearly and concisely.

Structure response:

Explanation:
(short explanation)

Key Legal Principles:
- point
- point

Limit to 120 words.

Question:
{query}
"""

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )

                if hasattr(response, "text"):
                    ai_text = response.text
                else:
                    ai_text = str(response)

            except Exception as e:

                ai_text = f"AI error: {str(e)}"

        ai_text = self.format_ai_text(ai_text)

        self.chat.append(f"<b>⚖ AI Legal Assistant:</b><br>{ai_text}")

        # ======================================
        # STEP 2 — FIND RELEVANT CASES
        # ======================================

        try:

            results = self.engine.search(query)

        except Exception as e:

            self.chat.append(f"Search error: {str(e)}")
            results = []

        if results:

            self.chat.append("<br><b>📚 Relevant Cases:</b><br>")

            for case in results[:3]:

                case_id = case.get("case_id", "Unknown")
                summary = case.get("summary", "Summary unavailable")

                self.chat.append(
                    f"""
                    <div style='margin-left:10px'>
                    <b>Case ID:</b> {case_id}<br>
                    <i>{summary}</i><br><br>
                    </div>
                    """
                )

        else:

            self.chat.append("No relevant cases found.")

        # ======================================
        # AUTO SCROLL
        # ======================================

        scrollbar = self.chat.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
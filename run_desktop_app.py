import sys
import os
from dotenv import load_dotenv

# ✅ LOAD ENV VARIABLES (VERY IMPORTANT)
load_dotenv()

# OPTIONAL DEBUG (remove later)
print("🔑 GEMINI KEY:", os.getenv("GEMINI_API_KEY"))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont

# MAIN WINDOW
from app.main_window import MainWindow

# AUTH WINDOW
from app.auth.auth_window import AuthWindow


# Keep global reference
main_window = None
auth_window = None


def main():

    app = QApplication(sys.argv)
    app.setFont(QFont("Helvetica", 10))

    # ==================================================
    # GLOBAL THEME
    # ==================================================

    app.setStyleSheet("""

    QMainWindow {
        background-color: #f4f6f9;
    }

    QWidget#sidebar {
        background-color: #0f2a44;
    }

    QWidget#sidebar QPushButton {
        color: #e5e7eb;
        border: none;
        text-align: left;
        padding: 10px 16px;
        font-size: 14px;
    }

    QWidget#sidebar QPushButton:hover {
        background-color: #1e3a5c;
    }

    QWidget#header {
        background-color: white;
        border-bottom: 1px solid #e5e7eb;
    }

    QFrame#card {
        background: white;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
        padding: 18px;
    }

    QLineEdit {
        border: 1px solid #d1d5db;
        border-radius: 8px;
        padding: 8px;
        background: white;
    }

    QPushButton {
        background-color: #d4af37;
        color: black;
        border-radius: 6px;
        padding: 8px 14px;
    }

    QPushButton:hover {
        background-color: #c39b2e;
    }

    """)

    # ==================================================
    # SAFE LOGIN HANDLER
    # ==================================================

    def open_main_window(user):

        global main_window, auth_window

        try:
            if auth_window:
                auth_window.close()

            main_window = MainWindow(user)
            main_window.show()

            print("✅ Main window opened successfully")

        except Exception as e:
            print("❌ Login handler exception:", repr(e))

    # ==================================================
    # AUTH WINDOW
    # ==================================================

    global auth_window
    auth_window = AuthWindow(open_main_window)
    auth_window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
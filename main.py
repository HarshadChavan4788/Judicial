# run_desktop_app.py

import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from app.auth.auth_window import AuthWindow
from app.main_window import MainWindow


# Keep reference to main window
main_window = None


# ======================================================
# LAUNCH MAIN WINDOW AFTER LOGIN
# ======================================================

def launch_main_window(user):

    global main_window

    main_window = MainWindow(user)
    main_window.show()


# ======================================================
# MAIN APPLICATION ENTRY
# ======================================================

def main():

    # Enable high DPI scaling
    QApplication.setAttribute(
        Qt.ApplicationAttribute.AA_EnableHighDpiScaling
    )

    app = QApplication(sys.argv)

    # --------------------------------------------------
    # GLOBAL STYLE
    # --------------------------------------------------

    app.setStyleSheet("""
    QMainWindow {
        background-color: #f4f6f8;
    }

    QWidget {
        font-family: "Segoe UI";
        font-size: 13px;
    }

    QPushButton {
        background-color: #3a3a3a;
        color: white;
        border-radius: 8px;
        padding: 8px 12px;
        font-size: 13px;
    }

    QPushButton:hover {
        background-color: #4a4a4a;
    }

    QPushButton:pressed {
        background-color: #2b2b2b;
    }

    QLineEdit {
        padding: 8px;
        border-radius: 6px;
        border: 1px solid #dcdcdc;
    }

    QLabel#title {
        font-size: 22px;
        font-weight: bold;
        color: #2c3e50;
    }

    QFrame#card {
        background: white;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
        padding: 16px;
    }

    QScrollArea {
        border: none;
    }
    """)

    # --------------------------------------------------
    # AUTH WINDOW
    # --------------------------------------------------

    auth_window = AuthWindow(launch_main_window)
    auth_window.show()

    sys.exit(app.exec())


# ======================================================
# RUN PROGRAM
# ======================================================

if __name__ == "__main__":
    main()
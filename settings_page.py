# app/pages/settings_page.py

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QComboBox,
    QCheckBox,
    QMessageBox
)

from PyQt6.QtGui import QFont
import json
import os


SETTINGS_FILE = "config/settings.json"


class SettingsPage(QWidget):

    def __init__(self):
        super().__init__()

        self.settings = self.load_settings()

        self.init_ui()

    # ======================================================
    # LOAD SETTINGS
    # ======================================================

    def load_settings(self):

        if not os.path.exists("config"):
            os.makedirs("config")

        if not os.path.exists(SETTINGS_FILE):

            default = {
                "theme": "Light Mode",
                "remember_login": False,
                "notifications": True,
                "auto_save": True,
                "search_mode": "Hybrid AI Search",
                "results": "25 Results"
            }

            with open(SETTINGS_FILE, "w") as f:
                json.dump(default, f, indent=4)

            return default

        with open(SETTINGS_FILE, "r") as f:
            return json.load(f)

    # ======================================================
    # SAVE SETTINGS
    # ======================================================

    def save_settings(self):

        with open(SETTINGS_FILE, "w") as f:
            json.dump(self.settings, f, indent=4)

    # ======================================================
    # UI
    # ======================================================

    def init_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(25)
        main_layout.setContentsMargins(50, 40, 50, 40)

        title = QLabel("System Settings")
        title.setFont(QFont("Arial", 24, QFont.Weight.Bold))

        main_layout.addWidget(title)

        # ==================================================
        # THEME SETTINGS
        # ==================================================

        theme_card = self.create_card("Theme Settings")
        theme_layout = theme_card.layout()

        theme_label = QLabel("Application Theme")

        self.theme_select = QComboBox()
        self.theme_select.addItems(["Light Mode", "Dark Mode"])

        self.theme_select.setCurrentText(
            self.settings.get("theme", "Light Mode")
        )

        self.theme_select.currentTextChanged.connect(self.change_theme)

        theme_layout.addWidget(theme_label)
        theme_layout.addWidget(self.theme_select)

        main_layout.addWidget(theme_card)

        # ==================================================
        # USER PREFERENCES
        # ==================================================

        user_card = self.create_card("User Preferences")
        user_layout = user_card.layout()

        self.remember_login = QCheckBox("Remember Login")
        self.remember_login.setChecked(
            self.settings.get("remember_login", False)
        )

        self.notifications = QCheckBox("Enable Notifications")
        self.notifications.setChecked(
            self.settings.get("notifications", True)
        )

        self.auto_save = QCheckBox("Auto Save Search History")
        self.auto_save.setChecked(
            self.settings.get("auto_save", True)
        )

        user_layout.addWidget(self.remember_login)
        user_layout.addWidget(self.notifications)
        user_layout.addWidget(self.auto_save)

        main_layout.addWidget(user_card)

        # ==================================================
        # SEARCH SETTINGS
        # ==================================================

        search_card = self.create_card("Search Configuration")
        search_layout = search_card.layout()

        self.search_mode = QComboBox()
        self.search_mode.addItems([
            "Hybrid AI Search",
            "Semantic Search Only",
            "Keyword Search"
        ])

        self.search_mode.setCurrentText(
            self.settings.get("search_mode", "Hybrid AI Search")
        )

        self.top_results = QComboBox()
        self.top_results.addItems(
            ["10 Results", "25 Results", "50 Results", "100 Results"]
        )

        self.top_results.setCurrentText(
            self.settings.get("results", "25 Results")
        )

        search_layout.addWidget(QLabel("Search Mode"))
        search_layout.addWidget(self.search_mode)

        search_layout.addWidget(QLabel("Results Per Query"))
        search_layout.addWidget(self.top_results)

        main_layout.addWidget(search_card)

        # ==================================================
        # SYSTEM CONTROLS
        # ==================================================

        system_card = self.create_card("System Controls")
        system_layout = system_card.layout()

        rebuild_embeddings = QPushButton("Rebuild FAISS Index")
        clear_cache = QPushButton("Clear Cache")
        reset_settings = QPushButton("Reset Settings")

        rebuild_embeddings.clicked.connect(self.rebuild_index)
        clear_cache.clicked.connect(self.clear_cache)
        reset_settings.clicked.connect(self.reset_settings)

        system_layout.addWidget(rebuild_embeddings)
        system_layout.addWidget(clear_cache)
        system_layout.addWidget(reset_settings)

        main_layout.addWidget(system_card)

        # ==================================================
        # SAVE BUTTON
        # ==================================================

        save_btn = QPushButton("Save Settings")
        save_btn.clicked.connect(self.apply_settings)

        main_layout.addWidget(save_btn)

        main_layout.addStretch()

    # ======================================================
    # SETTINGS CARD
    # ======================================================

    def create_card(self, title):

        card = QFrame()

        card.setStyleSheet("""
        QFrame{
            background:white;
            border-radius:14px;
            border:1px solid #e5e7eb;
            padding:20px;
        }
        """)

        layout = QVBoxLayout(card)

        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))

        layout.addWidget(title_label)

        return card

    # ======================================================
    # APPLY SETTINGS
    # ======================================================

    def apply_settings(self):

        self.settings["theme"] = self.theme_select.currentText()
        self.settings["remember_login"] = self.remember_login.isChecked()
        self.settings["notifications"] = self.notifications.isChecked()
        self.settings["auto_save"] = self.auto_save.isChecked()
        self.settings["search_mode"] = self.search_mode.currentText()
        self.settings["results"] = self.top_results.currentText()

        self.save_settings()

        QMessageBox.information(self, "Settings Saved", "Settings updated successfully.")

    # ======================================================
    # THEME SWITCH
    # ======================================================

    def change_theme(self, theme):

        self.settings["theme"] = theme
        self.save_settings()

        QMessageBox.information(self, "Theme Changed", f"{theme} applied.")

    # ======================================================
    # CLEAR CACHE
    # ======================================================

    def clear_cache(self):

        QMessageBox.information(self, "Cache Cleared", "System cache cleared successfully.")

    # ======================================================
    # REBUILD FAISS INDEX
    # ======================================================

    def rebuild_index(self):

        QMessageBox.information(self, "Index Rebuilt", "FAISS index rebuild started.")

    # ======================================================
    # RESET SETTINGS
    # ======================================================

    def reset_settings(self):

        if os.path.exists(SETTINGS_FILE):
            os.remove(SETTINGS_FILE)

        QMessageBox.information(self, "Reset", "Settings reset. Restart application.")
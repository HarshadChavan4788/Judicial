# app/main_window.py

from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QStackedWidget,
    QScrollArea
)

# COMPONENTS
from app.components.sidebar import Sidebar
from app.components.header_bar import HeaderBar

# PAGES
from app.pages.dashboard_page import DashboardPage
from app.pages.search_page import SearchPage
from app.pages.judge_page import JudgePage
from app.pages.citation_page import CitationPage
from app.pages.trend_page import TrendPage
from app.pages.predict_page import PredictPage
from app.pages.chatbot_page import ChatbotPage
# ❌ HIDDEN (not deleted)
# from app.pages.saved_cases_page import SavedCasesPage
from app.pages.reports_page import ReportsPage
from app.pages.profile_page import ProfilePage
from app.pages.settings_page import SettingsPage
from app.pages.about_page import AboutPage
from app.pages.edit_profile_page import EditProfilePage
from app.pages.bookmarks_page import BookmarksPage

from services.db_service import DBService


class MainWindow(QMainWindow):

    def __init__(self, user=None):
        super().__init__()

        self.user = user

        self.setWindowTitle("Judicial Intelligence Desktop Suite")
        self.resize(1450, 920)

        self.init_ui()

    # ======================================================
    def make_scrollable(self, widget):

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(widget)

        return scroll

    # ======================================================
    def init_ui(self):

        main_widget = QWidget()
        self.setCentralWidget(main_widget)

        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # SIDEBAR
        self.sidebar = Sidebar()

        # CONTENT AREA
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)

        self.header = HeaderBar(self.user)
        self.stack = QStackedWidget()

        # --------------------------------------------------
        # LOAD DASHBOARD STATS
        # --------------------------------------------------
        db = DBService()

        try:
            stats = db.get_stats()
        except Exception as e:
            print("Stats loading error:", e)
            stats = {
                "total": 0,
                "allowed": 0,
                "dismissed": 0
            }
        finally:
            db.close()

        # --------------------------------------------------
        # CREATE PAGES
        # --------------------------------------------------
        self.pages = {}

        self.pages["dashboard"] = DashboardPage(stats)
        self.pages["search"] = SearchPage()
        self.pages["judge"] = JudgePage()
        self.pages["citation"] = CitationPage()
        self.pages["trend"] = TrendPage()
        self.pages["predict"] = PredictPage()

        # ❌ REMOVED FROM UI
        # self.pages["saved"] = SavedCasesPage()

        self.pages["reports"] = ReportsPage()
        self.pages["chatbot"] = ChatbotPage()
        self.pages["bookmarks"] = BookmarksPage()

        # PROFILE
        self.profile_page = ProfilePage(self.user)
        self.pages["profile"] = self.profile_page

        # EDIT PROFILE
        self.edit_profile_page = EditProfilePage(self.user)

        self.pages["settings"] = SettingsPage()
        self.pages["about"] = AboutPage()

        # --------------------------------------------------
        # ADD TO STACK
        # --------------------------------------------------
        self.page_indexes = {}

        for name, page in self.pages.items():
            scroll_page = self.make_scrollable(page)
            index = self.stack.addWidget(scroll_page)
            self.page_indexes[name] = index

        # EDIT PROFILE PAGE
        self.edit_profile_scroll = self.make_scrollable(self.edit_profile_page)
        self.edit_profile_index = self.stack.addWidget(self.edit_profile_scroll)

        # --------------------------------------------------
        # PROFILE EDIT CONNECTION
        # --------------------------------------------------
        if hasattr(self.profile_page, "edit_profile_clicked"):
            self.profile_page.edit_profile_clicked.connect(self.open_edit_profile)

        # --------------------------------------------------
        # SIDEBAR CONNECTIONS
        # --------------------------------------------------
        self.sidebar.dashboard.clicked.connect(lambda: self.switch_page("dashboard"))
        self.sidebar.search.clicked.connect(lambda: self.switch_page("search"))
        self.sidebar.judge.clicked.connect(lambda: self.switch_page("judge"))
        self.sidebar.citation.clicked.connect(lambda: self.switch_page("citation"))
        self.sidebar.trend.clicked.connect(lambda: self.switch_page("trend"))
        self.sidebar.predict.clicked.connect(lambda: self.switch_page("predict"))

        # ❌ REMOVE THIS LINE (IMPORTANT)
        # self.sidebar.saved.clicked.connect(lambda: self.switch_page("saved"))

        if hasattr(self.sidebar, "bookmarks"):
            self.sidebar.bookmarks.clicked.connect(lambda: self.switch_page("bookmarks"))

        self.sidebar.reports.clicked.connect(lambda: self.switch_page("reports"))
        self.sidebar.chatbot.clicked.connect(lambda: self.switch_page("chatbot"))
        self.sidebar.profile.clicked.connect(lambda: self.switch_page("profile"))
        self.sidebar.settings.clicked.connect(lambda: self.switch_page("settings"))
        self.sidebar.about.clicked.connect(lambda: self.switch_page("about"))

        # --------------------------------------------------
        # LAYOUT
        # --------------------------------------------------
        content_layout.addWidget(self.header)
        content_layout.addWidget(self.stack)

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(content)

        main_layout.setStretch(0, 1)
        main_layout.setStretch(1, 5)

        # DEFAULT PAGE
        self.switch_page("dashboard")

    # ======================================================
    def switch_page(self, page_name):

        if page_name in self.page_indexes:

            # refresh bookmarks dynamically
            if page_name == "bookmarks":
                page = self.pages["bookmarks"]
                if hasattr(page, "load_bookmarks"):
                    page.load_bookmarks()

            self.stack.setCurrentIndex(self.page_indexes[page_name])

    # ======================================================
    def open_edit_profile(self):

        self.stack.setCurrentIndex(self.edit_profile_index)
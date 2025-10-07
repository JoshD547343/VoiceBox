from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFrame
from PyQt6.QtCore import Qt
from dashboard import DashboardPage
from vote_now import VoteNowWindow
from view_result import ViewResultWindow
from settings import SettingsPage


class UserDashboardWindow(QWidget):
    def __init__(self, username, logout_callback):
        super().__init__()
        self.username = username
        self.logout_callback = logout_callback
        self.setWindowTitle("User Dashboard - Voice Box")
        self.resize(900, 500)

        # === Main Layout ===
        main_layout = QHBoxLayout(self)

        # === Left Navigation Bar ===
        nav_bar = QFrame()
        nav_bar.setFixedWidth(200)
        nav_bar.setStyleSheet("background-color: #006633; color: white;")
        nav_layout = QVBoxLayout(nav_bar)

        # 👤 User label
        user_label = QLabel(f"👤 {self.username}")
        user_label.setStyleSheet("font-size: 16px; font-weight: bold; color: white; margin-bottom: 20px;")
        nav_layout.addWidget(user_label, alignment=Qt.AlignmentFlag.AlignCenter)

        # 📋 Buttons
        self.btn_dashboard = QPushButton("Dashboard")
        self.btn_vote = QPushButton("Vote Now")
        self.btn_result = QPushButton("View Results")
        self.btn_settings = QPushButton("Settings")
        self.btn_logout = QPushButton("Logout")

        # Style all buttons
        for btn in [self.btn_dashboard, self.btn_vote, self.btn_result, self.btn_settings]:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #00994d;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 10px;
                    margin-bottom: 5px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #00b359;
                }
            """)
            nav_layout.addWidget(btn)

        # Logout button (different style)
        self.btn_logout.setStyleSheet("""
            QPushButton {
                background-color: #d3d3d3;
                color: black;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #bfbfbf;
            }
        """)
        nav_layout.addWidget(self.btn_logout)
        nav_layout.addStretch()

        # === Right Content Area ===
        self.content_frame = QFrame()
        self.content_layout = QVBoxLayout(self.content_frame)
        self.content_layout.setContentsMargins(20, 20, 20, 20)

        # Add both parts to main layout
        main_layout.addWidget(nav_bar)
        main_layout.addWidget(self.content_frame)

        # === Connect Buttons ===
        self.btn_dashboard.clicked.connect(self.show_dashboard)
        self.btn_vote.clicked.connect(self.show_vote_now)
        self.btn_result.clicked.connect(self.show_view_result)
        self.btn_settings.clicked.connect(self.show_settings)
        self.btn_logout.clicked.connect(self.logout)

        # === Default Page ===
        self.current_page = None
        self.show_dashboard()

    # === Page Management ===
    def clear_content(self):
        if self.current_page:
            self.content_layout.removeWidget(self.current_page)
            self.current_page.deleteLater()
            self.current_page = None

    def show_dashboard(self):
        self.clear_content()
        self.current_page = DashboardPage(self.username)
        self.content_layout.addWidget(self.current_page)

    def show_vote_now(self):
        self.clear_content()
        self.current_page = VoteNowWindow(self.username)
        self.content_layout.addWidget(self.current_page)

    def show_view_result(self):
        self.clear_content()
        self.current_page = ViewResultWindow(self.username)
        self.content_layout.addWidget(self.current_page)

    def show_settings(self):
        self.clear_content()
        self.current_page = SettingsPage(self.username)
        self.content_layout.addWidget(self.current_page)

    def logout(self):
        self.close()
        self.logout_callback()

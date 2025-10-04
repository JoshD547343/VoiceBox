# admin_dashboard.py
from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QPushButton, QHBoxLayout, QLabel, QFrame


class AdminDashboard(QMainWindow):
    def __init__(self, username, switch_to_login):
        super().__init__()
        self.username = username
        self.switch_to_login = switch_to_login

        self.setWindowTitle("Admin Panel")
        self.setGeometry(200, 100, 1000, 600)

        # central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # main layout: nav bar (left) + content (right)
        main_layout = QHBoxLayout(central_widget)

        # === Left Nav Bar ===
        self.nav_bar = QFrame()
        self.nav_bar.setFixedWidth(200)
        self.nav_bar.setStyleSheet("background-color: #005f99;")
        nav_layout = QVBoxLayout(self.nav_bar)

        # buttons
        self.dashboard_btn = QPushButton("🏠 Dashboard")
        self.election_btn = QPushButton("🗳 Manage Elections")
        self.candidate_btn = QPushButton("👤 Manage Candidates")
        self.voter_btn = QPushButton("🧑 Manage Voters")
        self.results_btn = QPushButton("📊 Voter Results")
        self.analytics_btn = QPushButton("📈 Reports & Analytics")
        self.logout_btn = QPushButton("🚪 Logout")

        for btn in [
            self.dashboard_btn, self.election_btn, self.candidate_btn,
            self.voter_btn, self.results_btn, self.analytics_btn, self.logout_btn
        ]:
            btn.setStyleSheet("background-color: #007acc; color: white; padding: 8px;")
            nav_layout.addWidget(btn)

        nav_layout.addStretch()

        # === Right Content Area ===
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)

        # add both areas to layout
        main_layout.addWidget(self.nav_bar)
        main_layout.addWidget(self.content_widget)

        # default dashboard content
        self.show_dashboard()

        # connect navigation
        self.dashboard_btn.clicked.connect(self.open_dashboard)
        self.election_btn.clicked.connect(self.open_manage_elections)
        self.candidate_btn.clicked.connect(self.open_manage_candidates)
        self.voter_btn.clicked.connect(self.open_manage_voters)
        self.results_btn.clicked.connect(self.open_results)
        self.analytics_btn.clicked.connect(self.open_analytics)
        self.logout_btn.clicked.connect(self.logout)

    # ========= Helpers =========
    def clear_content(self):
        """Remove all widgets from content area"""
        for i in reversed(range(self.content_layout.count())):
            widget = self.content_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

    def show_dashboard(self):
        self.clear_content()
        label = QLabel(f"📊 Welcome to the Dashboard, {self.username}!")
        label.setStyleSheet("font-size: 20px; font-weight: bold;")
        self.content_layout.addWidget(label)

    # ========= Navigation =========
    def open_dashboard(self):
        from admin_dashboard import AdminDashboard
        self.switch_window(AdminDashboard)

    def open_manage_elections(self):
        from manage_election import ManageElectionWindow
        self.switch_window(ManageElectionWindow)

    def open_manage_candidates(self):
        from manage_candidates import ManageCandidatesWindow
        self.switch_window(ManageCandidatesWindow)

    def open_manage_voters(self):
        from manage_voters import ManageVotersWindow
        self.switch_window(ManageVotersWindow)

    def open_results(self):
        from results_window import ResultsWindow
        self.switch_window(ResultsWindow)

    def open_analytics(self):
        from analytics_window import AnalyticsWindow
        self.switch_window(AnalyticsWindow)

    def switch_window(self, window_class):
        """Close current window and open the selected one"""
        self.new_window = window_class(self.username, self.switch_to_login)
        self.new_window.show()
        self.close()

    def logout(self):
        self.close()
        self.switch_to_login()

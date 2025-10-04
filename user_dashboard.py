from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QMessageBox


class UserDashboardWindow(QWidget):
    def __init__(self, username, switch_to_login):
        super().__init__()
        self.setWindowTitle("User Dashboard")
        self.switch_to_login = switch_to_login

        self.resize(900, 500)

        # === Main Layout ===
        main_layout = QHBoxLayout(self)

        # === Left Navigation Bar ===
        nav_bar = QFrame()
        nav_bar.setFixedWidth(200)
        nav_bar.setStyleSheet("background-color: #006633;")  # green color
        nav_layout = QVBoxLayout(nav_bar)

        # User label
        user_label = QLabel(f"👤 {username}")
        user_label.setStyleSheet("color: white; font-size: 16px;")
        nav_layout.addWidget(user_label)

        # User buttons
        dashboard_btn = QPushButton("Dashboard")
        dashboard_btn.setStyleSheet("background-color: #00994d; color: white;")
        nav_layout.addWidget(dashboard_btn)

        vote_btn = QPushButton("Vote Now")
        vote_btn.setStyleSheet("background-color: #00994d; color: white;")
        nav_layout.addWidget(vote_btn)

        results_btn = QPushButton("View Results")
        results_btn.setStyleSheet("background-color: #00994d; color: white;")
        nav_layout.addWidget(results_btn)

        # Settings
        settings_btn = QPushButton("Settings")
        settings_btn.setStyleSheet("background-color: #00994d; color: white;")
        settings_btn.clicked.connect(lambda: self.show_profile(username))
        nav_layout.addWidget(settings_btn)

        # Logout
        logout_btn = QPushButton("Logout")
        logout_btn.setStyleSheet("background-color: #d3d3d3;")
        logout_btn.clicked.connect(self.handle_logout)
        nav_layout.addWidget(logout_btn)

        nav_layout.addStretch()

        # === Right Content Area ===
        content_area = QFrame()
        content_layout = QVBoxLayout(content_area)

        welcome_label = QLabel(f"Welcome, {username}!")
        welcome_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        content_layout.addWidget(welcome_label)

        message = QLabel("This is your personal dashboard.\nHere you can vote and view results.")
        content_layout.addWidget(message)

        content_layout.addStretch()

        # Add to main layout
        main_layout.addWidget(nav_bar)
        main_layout.addWidget(content_area)

    def show_profile(self, username):
        QMessageBox.information(self, "Profile", f"👤 Username: {username}")

    def handle_logout(self):
        self.close()
        self.switch_to_login()

import sys
from PyQt6.QtWidgets import QApplication
from register import RegisterWindow
from login import LoginWindow
from admin_dashboard import AdminDashboard
from user_dashboard import UserDashboardWindow  # ✅ add user dashboard


class App:
    def __init__(self):
        self.users = {}  # temporary in-memory storage
        self.app = QApplication(sys.argv)

        # 🌈 Global Stylesheet
        self.app.setStyleSheet("""
            QWidget {
                background-color: skyblue;
                font-family: Segoe UI, Arial, sans-serif;
            }
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #333;
            }
            QLineEdit {
                padding: 10px;
                border: 2px solid #87ceeb;
                border-radius: 6px;
                background: white;
                font-size: 14px;
            }
            QPushButton {
                background-color: #007acc;
                color: white;
                font-weight: bold;
                border-radius: 6px;
                padding: 10px 18px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #005f99;
            }
            QPushButton:pressed {
                background-color: #004466;
            }
        """)

        # Keep references to windows so they don't close
        self.login_window = None
        self.register_window = None
        self.dashboard_window = None

        self.show_login()

    def show_login(self):
        if self.login_window:
            self.login_window.close()
        self.login_window = LoginWindow(
            self.users,
            self.show_register,
            self.show_user_dashboard,
            self.show_admin_dashboard   # ✅ pass both dashboards
        )
        self.login_window.resize(900, 500)
        self.login_window.show()

    def show_register(self):
        if self.register_window:
            self.register_window.close()
        self.register_window = RegisterWindow(self.users, self.show_login)
        self.register_window.resize(900, 500)
        self.register_window.show()

    def show_admin_dashboard(self, username):
        if self.dashboard_window:
            self.dashboard_window.close()
        self.dashboard_window = AdminDashboard(username, self.show_login)
        self.dashboard_window.resize(900, 500)
        self.dashboard_window.show()

    def show_user_dashboard(self, username):
        if self.dashboard_window:
            self.dashboard_window.close()
        self.dashboard_window = UserDashboardWindow(username, self.show_login)
        self.dashboard_window.resize(900, 500)
        self.dashboard_window.show()

    def run(self):
        sys.exit(self.app.exec())


if __name__ == "__main__":
    App().run()

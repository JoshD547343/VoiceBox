import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt
from database import connect_db
import mysql.connector


class LoginWindow(QMainWindow):
    def __init__(self, switch_to_register=None, switch_to_user_dashboard=None, switch_to_admin_dashboard=None):
        super().__init__()
        self.setWindowTitle("Login - Voice Box")

        self.switch_to_register = switch_to_register
        self.switch_to_user_dashboard = switch_to_user_dashboard
        self.switch_to_admin_dashboard = switch_to_admin_dashboard

        # 🌈 Main Layout
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # 📦 Card Style Container
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: white;
                border-radius: 12px;
                padding: 30px;
                max-width: 400px;
            }
            QLabel {
                font-size: 14px;
                font-weight: bold;
            }
            QLineEdit {
                padding: 8px;
                border: 2px solid #87ceeb;
                border-radius: 6px;
            }
            QPushButton {
                background-color: #007acc;
                color: white;
                font-weight: bold;
                border-radius: 6px;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #005f99;
            }
        """)

        card_layout = QVBoxLayout(card)

        # 🏷 Title
        title = QLabel("Welcome to Voice Box")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        card_layout.addWidget(title)

        # 📝 Username (Student ID placeholder)
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your Student ID")
        card_layout.addWidget(self.username_input)

        # 🔑 Password
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        card_layout.addWidget(self.password_input)

        # 🔘 Buttons
        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.login)
        card_layout.addWidget(login_btn)

        register_btn = QPushButton("Register")
        register_btn.clicked.connect(self.safe_switch_to_register)
        register_btn.setStyleSheet("background-color: green;")
        card_layout.addWidget(register_btn)

        # 🧱 Assemble layout
        main_layout.addWidget(card, alignment=Qt.AlignmentFlag.AlignCenter)
        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

    # ✅ Prevent crash if callback is missing
    def safe_switch_to_register(self):
        if callable(self.switch_to_register):
            self.switch_to_register()
        else:
            QMessageBox.information(self, "Info", "Registration window not connected yet.")

    # 🧠 Login logic (with admin + user shortcuts)
    def login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Error", "Please fill in all fields.")
            return

        # 🧱 Admin shortcut (safe and won’t crash if not connected)
        if username == "admin" and password == "admin":
            QMessageBox.information(self, "Admin Login", "Welcome, Admin!")
            if callable(self.switch_to_admin_dashboard):
                self.switch_to_admin_dashboard("admin")
            else:
                QMessageBox.information(self, "Info", "Admin dashboard not connected yet.")
            return

        # 🧍 User shortcut (for testing user dashboard)
        if username == "user" and password == "user":
            QMessageBox.information(self, "User Login", "Welcome, Test User!")
            if callable(self.switch_to_user_dashboard):
                self.switch_to_user_dashboard("Test User")
            else:
                QMessageBox.information(self, "Info", "User dashboard not connected yet.")
            return

        # 🔌 Connect to database for normal users
        conn = connect_db()
        if not conn:
            QMessageBox.critical(self, "Database Error", "Unable to connect to the database.")
            return

        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM users WHERE username = %s AND password = %s",
                (username, password)
            )
            user = cursor.fetchone()

            if user:
                QMessageBox.information(self, "Success", f"Welcome, {user['fullname']}!")
                if callable(self.switch_to_user_dashboard):
                    self.switch_to_user_dashboard(user['fullname'])
                else:
                    QMessageBox.information(self, "Info", "User dashboard not connected yet.")
            else:
                QMessageBox.warning(self, "Error", "Invalid Student ID or Password.")

        except mysql.connector.Error as err:
            QMessageBox.critical(self, "Database Error", f"MySQL Error:\n{err}")

        finally:
            if conn:
                conn.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.resize(500, 400)
    window.show()
    sys.exit(app.exec())

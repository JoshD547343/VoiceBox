from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QFrame
from PyQt6.QtCore import Qt


class LoginWindow(QWidget):
    def __init__(self, users, switch_to_register, switch_to_dashboard, switch_to_admin_dashboard=None):
        super().__init__()
        self.users = users
        self.switch_to_register = switch_to_register
        self.switch_to_dashboard = switch_to_dashboard
        self.switch_to_admin_dashboard = switch_to_admin_dashboard  # optional, if you have an admin dashboard

        self.setWindowTitle("Voting System - Login")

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

        title = QLabel("Welcome to Voice Box")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        card_layout.addWidget(title)

        # 📝 Username & Password Inputs
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your Student ID")
        card_layout.addWidget(self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        card_layout.addWidget(self.password_input)

        # 🔘 Buttons
        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.login)
        card_layout.addWidget(login_btn)

        register_btn = QPushButton("Register")
        register_btn.clicked.connect(self.switch_to_register)
        register_btn.setStyleSheet("background-color: green;")
        card_layout.addWidget(register_btn)

        main_layout.addWidget(card, alignment=Qt.AlignmentFlag.AlignCenter)
        self.setLayout(main_layout)

    def login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()

        # 🔑 Admin special login (optional)
        if username == "admin" and password == "admin123":
            QMessageBox.information(self, "Admin Login", "Welcome, Admin!")
            if self.switch_to_admin_dashboard:
                self.switch_to_admin_dashboard(username)
            self.close()
            return

        # 👤 Regular users
        if username in self.users and self.users[username]["password"] == password:
            first_name = self.users[username].get("first_name", "")
            last_name = self.users[username].get("last_name", "")
            full_name = f"{first_name} {last_name}".strip()

            QMessageBox.information(self, "Success", f"Welcome, {full_name}!")
            self.switch_to_dashboard(username)
            self.close()
        else:
            QMessageBox.warning(self, "Error", "Invalid Student ID or Password.")

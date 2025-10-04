from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QFrame, QGridLayout
from PyQt6.QtCore import Qt


class RegisterWindow(QWidget):
    def __init__(self, users, switch_to_login):
        super().__init__()
        self.users = users
        self.switch_to_login = switch_to_login

        self.setWindowTitle("Register")

        # 🌈 Main Layout
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # 📦 Card Style
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: white;
                border-radius: 12px;
                padding: 30px;
                max-width: 600px;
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

        # 🏷️ Title
        title = QLabel("Create a New Account")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        card_layout.addWidget(title)

        # 📝 Grid Layout for Fields
        form_layout = QGridLayout()

        self.first_name_input = QLineEdit()
        self.first_name_input.setPlaceholderText("First Name")
        form_layout.addWidget(self.first_name_input, 0, 0)

        self.last_name_input = QLineEdit()
        self.last_name_input.setPlaceholderText("Last Name")
        form_layout.addWidget(self.last_name_input, 0, 1)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Student ID")
        form_layout.addWidget(self.username_input, 1, 0)

        self.year_input = QLineEdit()
        self.year_input.setPlaceholderText("Year Level")
        form_layout.addWidget(self.year_input, 1, 1)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addWidget(self.password_input, 2, 0)

        self.confirm_input = QLineEdit()
        self.confirm_input.setPlaceholderText("Confirm Password")
        self.confirm_input.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addWidget(self.confirm_input, 2, 1)

        card_layout.addLayout(form_layout)

        # 🔘 Buttons
        register_btn = QPushButton("Register")
        register_btn.clicked.connect(self.register)
        card_layout.addWidget(register_btn)

        login_btn = QPushButton("Already have an account? Login")
        login_btn.clicked.connect(self.switch_to_login)
        login_btn.setStyleSheet("background-color: green;")
        card_layout.addWidget(login_btn)

        main_layout.addWidget(card, alignment=Qt.AlignmentFlag.AlignCenter)
        self.setLayout(main_layout)

    def register(self):
        first_name = self.first_name_input.text().strip()
        last_name = self.last_name_input.text().strip()
        username = self.username_input.text().strip()
        year = self.year_input.text().strip()
        password = self.password_input.text()
        confirm = self.confirm_input.text()

        if not username or not password or not first_name or not last_name or not year:
            QMessageBox.warning(self, "Error", "All fields are required.")
            return

        if username in self.users:
            QMessageBox.warning(self, "Error", "Student ID already exists.")
            return

        if password != confirm:
            QMessageBox.warning(self, "Error", "Passwords do not match.")
            return

        # ✅ Save user info
        self.users[username] = {
            "password": password,
            "first_name": first_name,
            "last_name": last_name,
            "year_level": year
        }

        QMessageBox.information(self, "Success", "Registration successful!")
        self.switch_to_login()

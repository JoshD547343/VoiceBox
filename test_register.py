import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QFrame, QComboBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import mysql.connector


def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",   # Change if needed
        database="voice_box"
    )


class RegisterWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Voice Box - Register")
        self.resize(900, 600)
        self.setup_ui()

    def setup_ui(self):
        # 🌈 Main layout
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # 📦 Card style
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: white;
                border-radius: 16px;
                padding: 40px;
                max-width: 600px;
            }
            QLabel {
                font-size: 15px;
                font-weight: bold;
            }
            QLineEdit, QComboBox {
                padding: 10px;
                border: 2px solid #87ceeb;
                border-radius: 8px;
                font-size: 14px;
            }
            QPushButton {
                background-color: #007acc;
                color: white;
                font-weight: bold;
                border-radius: 8px;
                padding: 12px;
                font-size: 15px;
            }
            QPushButton:hover {
                background-color: #005f99;
            }
        """)

        card_layout = QVBoxLayout(card)

        # 🏷 Title
        title = QLabel("📝 Create Your Voice Box Account")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title.setStyleSheet("margin-bottom: 25px;")
        card_layout.addWidget(title)

        # 👤 Full Name
        self.fullname_input = QLineEdit()
        self.fullname_input.setPlaceholderText("Full Name")
        card_layout.addWidget(self.fullname_input)

        # 🆔 Student ID
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Student ID")
        card_layout.addWidget(self.username_input)

        # 🧑‍🎓 Year Level (dropdown example)
        self.year_input = QComboBox()
        self.year_input.addItems(["Select Year Level", "1st Year", "2nd Year", "3rd Year", "4th Year"])
        card_layout.addWidget(self.year_input)

        # 🔑 Password
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        card_layout.addWidget(self.password_input)

        # 🔁 Confirm Password
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("Confirm Password")
        self.confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        card_layout.addWidget(self.confirm_password_input)

        # 🔘 Register Button
        register_button = QPushButton("Register")
        register_button.clicked.connect(self.handle_register)
        card_layout.addWidget(register_button)

        # 🔙 Back to Login Button
        back_button = QPushButton("Back to Login")
        back_button.setStyleSheet("background-color: green;")
        back_button.clicked.connect(self.back_to_login)
        card_layout.addWidget(back_button)

        # 🧱 Assemble Layout
        main_layout.addWidget(card, alignment=Qt.AlignmentFlag.AlignCenter)
        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

    # 🧠 Register logic
    def handle_register(self):
        fullname = self.fullname_input.text().strip()
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        confirm_password = self.confirm_password_input.text().strip()
        year_level = self.year_input.currentText()

        if not fullname or not username or not password or not confirm_password or year_level == "Select Year Level":
            QMessageBox.warning(self, "Error", "Please fill in all fields.")
            return

        if password != confirm_password:
            QMessageBox.warning(self, "Error", "Passwords do not match.")
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            if cursor.fetchone():
                QMessageBox.warning(self, "Error", "Student ID already registered.")
                return

            query = "INSERT INTO users (full_name, username, password, year_level) VALUES (%s, %s, %s, %s)"
            cursor.execute(query, (fullname, username, password, year_level))
            conn.commit()

            QMessageBox.information(self, "Success", "Registration successful! You can now log in.")
            self.back_to_login()

        except mysql.connector.Error as err:
            QMessageBox.critical(self, "Database Error", str(err))

        finally:
            if 'conn' in locals() and conn.is_connected():
                conn.close()

    def back_to_login(self):
        from test_login import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RegisterWindow()
    window.show()
    sys.exit(app.exec())

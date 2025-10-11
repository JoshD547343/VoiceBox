import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import mysql.connector

# Import dashboards
from test_dashboard_admin import AdminDashboard
from test_dashboard_user import UserDashboard


# Database connection
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",   # Change if needed
        database="voice_box"
    )


class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Voice Box - Login")
        self.resize(900, 600)
        self.setup_ui()

    def setup_ui(self):
        # 🌈 Main layout
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # 📦 Card container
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
        title = QLabel("🔊 Welcome to Voice Box")
        title.setFont(QFont("Arial", 18))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("margin-bottom: 20px;")
        card_layout.addWidget(title)

        # 🧑 Username
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your Student ID")
        card_layout.addWidget(self.username_input)

        # 🔑 Password
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        card_layout.addWidget(self.password_input)

        # 🔘 Login button
        login_button = QPushButton("Login")
        login_button.clicked.connect(self.handle_login)
        card_layout.addWidget(login_button)

        # ➕ Register button
        register_button = QPushButton("Register")
        register_button.setStyleSheet("background-color: green;")
        register_button.clicked.connect(self.open_register)
        card_layout.addWidget(register_button)

        # 🧱 Assemble main layout
        main_layout.addWidget(card, alignment=Qt.AlignmentFlag.AlignCenter)
        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

    # 🧠 Login logic
    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Error", "Please enter both Student ID and Password.")
            return

        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)

            query = "SELECT * FROM users WHERE username = %s AND password = %s"
            cursor.execute(query, (username, password))
            user = cursor.fetchone()

            if user:
                QMessageBox.information(self, "Success", f"Welcome {user['full_name']}!")

                if user["username"].lower() == "admin":
                    self.dashboard = AdminDashboard()
                else:
                    self.dashboard = UserDashboard(user["username"])

                self.dashboard.show()
                self.close()
            else:
                QMessageBox.warning(self, "Error", "Invalid Student ID or Password.")

        except mysql.connector.Error as err:
            QMessageBox.critical(self, "Database Error", str(err))
        finally:
            if 'conn' in locals() and conn.is_connected():
                conn.close()

    def open_register(self):
        from test_register import RegisterWindow
        self.register_window = RegisterWindow()
        self.register_window.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())

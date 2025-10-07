import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt
from database import connect_db
import mysql.connector


class RegisterWindow(QMainWindow):
    def __init__(self, switch_to_login):
        super().__init__()
        self.setWindowTitle("Register - Voice Box")

        self.switch_to_login = switch_to_login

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

        # 🧾 Title
        title = QLabel("Create Your Voice Box Account")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        card_layout.addWidget(title)

        # 🧍 Full Name
        self.fullname_input = QLineEdit()
        self.fullname_input.setPlaceholderText("Full Name")
        card_layout.addWidget(self.fullname_input)

        # 🆔 Student ID (actually stored as username in DB)
        self.student_id_input = QLineEdit()
        self.student_id_input.setPlaceholderText("Student ID")
        card_layout.addWidget(self.student_id_input)

        # 🔑 Password
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        card_layout.addWidget(self.password_input)

        # 🎓 Year Level
        self.year_input = QLineEdit()
        self.year_input.setPlaceholderText("Year Level (e.g., 1st Year)")
        card_layout.addWidget(self.year_input)

        # 🔘 Buttons
        register_btn = QPushButton("Register")
        register_btn.clicked.connect(self.register_user)
        card_layout.addWidget(register_btn)

        login_btn = QPushButton("Back to Login")
        login_btn.setStyleSheet("background-color: green;")
        login_btn.clicked.connect(self.switch_to_login)
        card_layout.addWidget(login_btn)

        # 🧩 Add card to layout
        main_layout.addWidget(card, alignment=Qt.AlignmentFlag.AlignCenter)

        # ✅ Set as central widget
        main_widget = QWidget()
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)

    # 🧠 Register Logic
    def register_user(self):
        fullname = self.fullname_input.text().strip()
        username = self.student_id_input.text().strip()  # ✅ renamed variable
        password = self.password_input.text().strip()
        year = self.year_input.text().strip()

        if not fullname or not username or not password or not year:
            QMessageBox.warning(self, "Error", "Please fill in all fields.")
            return

        conn = connect_db()
        if not conn:
            QMessageBox.critical(self, "Database Error", "Unable to connect to the database.")
            return

        try:
            cursor = conn.cursor(dictionary=True)

            # ✅ Ensure table exists
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    fullname VARCHAR(100),
                    username VARCHAR(50) UNIQUE,
                    password VARCHAR(100),
                    year_level VARCHAR(50)
                )
            """)

            # ✅ Check for duplicates
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            if cursor.fetchone():
                QMessageBox.warning(self, "Error", "This Student ID is already registered.")
                return

            # ✅ Insert new user
            cursor.execute(
                "INSERT INTO users (fullname, username, password, year_level) VALUES (%s, %s, %s, %s)",
                (fullname, username, password, year)
            )
            conn.commit()

            QMessageBox.information(self, "Success", "Registration successful! You can now log in.")
            cursor.close()
            conn.close()

            if callable(self.switch_to_login):
                self.switch_to_login()

        except mysql.connector.Error as err:
            QMessageBox.critical(self, "Database Error", f"MySQL Error:\n{err}")

        finally:
            if conn:
                conn.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RegisterWindow(None)
    window.show()
    sys.exit(app.exec())

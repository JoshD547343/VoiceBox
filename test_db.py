import sys
import mysql.connector
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit,
    QPushButton, QTextEdit, QVBoxLayout, QMessageBox
)
from PyQt6.QtGui import QFont

class VoiceBox(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VotingSystem")
        self.setFixedSize(400, 500)
        self.init_ui()

    def init_ui(self):
        # 🧠 Title
        title_label = QLabel("🧠 Voting System Registration")
        title_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #333; margin-bottom: 15px;")

        # ✏️ Input fields
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Full Name")

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Student ID")

        self.year_input = QLineEdit()
        self.year_input.setPlaceholderText("Year Level")

        # 🎛️ Buttons
        submit_btn = QPushButton("Register")
        submit_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold;")
        submit_btn.clicked.connect(self.register_user)

        show_btn = QPushButton("Show All Users")
        show_btn.setStyleSheet("background-color: #2196F3; color: white; font-weight: bold;")
        show_btn.clicked.connect(self.fetch_users)

        # 📋 Text area for displaying users
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        self.result_box.setPlaceholderText("Registered users will appear here...")

        # 🧩 Layout setup
        layout = QVBoxLayout()
        layout.addWidget(title_label)
        layout.addWidget(self.name_input)
        layout.addWidget(self.username_input)
        layout.addWidget(self.year_input)
        layout.addWidget(submit_btn)
        layout.addWidget(show_btn)
        layout.addWidget(self.result_box)

        self.setLayout(layout)
        self.setStyleSheet("background-color: #f5f5f5; font-family: Arial;")

    # 🧩 Connect to database
    def get_connection(self):
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="",  # ← Add your MySQL password if needed
            database="voice_box"
        )

    # 💾 Register user
    def register_user(self):
        full_name = self.name_input.text().strip()
        username = self.username_input.text().strip()
        year_level = self.year_input.text().strip()

        if not full_name or not username or not year_level:
            QMessageBox.warning(self, "Input Error", "Please fill in all fields.")
            return

        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (full_name, username, year_level)
                VALUES (%s, %s, %s)
            """, (full_name, username, year_level))
            conn.commit()

            QMessageBox.information(self, "Success", "User registered successfully!")

            # Clear input fields
            self.name_input.clear()
            self.username_input.clear()
            self.year_input.clear()

        except mysql.connector.Error as err:
            QMessageBox.critical(self, "Database Error", str(err))
        finally:
            if 'conn' in locals() and conn.is_connected():
                conn.close()

    # 📋 Fetch and display all users
    def fetch_users(self):
        try:
            conn = self.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users")
            users = cursor.fetchall()

            self.result_box.clear()

            if users:
                output = "📋 Registered Users:\n\n"
                for user in users:
                    output += f"ID: {user['id']} | Name: {user['full_name']} | Student ID: {user['username']} | Year: {user['year_level']}\n"
                self.result_box.setText(output)
            else:
                self.result_box.setText("⚠️ No users found in the database.")

        except mysql.connector.Error as err:
            QMessageBox.critical(self, "Database Error", str(err))
        finally:
            if 'conn' in locals() and conn.is_connected():
                conn.close()


# 🚀 Run the app
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VoiceBox()
    window.show()
    sys.exit(app.exec())

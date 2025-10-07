from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QMessageBox
from PyQt6.QtCore import Qt

class SettingsPage(QWidget):
    def __init__(self, username):
        super().__init__()
        layout = QVBoxLayout()

        title = QLabel("⚙️ Settings")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 20px;")
        layout.addWidget(title)

        name_label = QLabel(f"👤 Logged in as: {username}")
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(name_label)

        btn_change_pass = QPushButton("Change Password (Coming Soon)")
        btn_change_pass.setStyleSheet("background-color: gray; color: white; padding: 10px; border-radius: 6px;")
        layout.addWidget(btn_change_pass, alignment=Qt.AlignmentFlag.AlignCenter)

        btn_about = QPushButton("About App")
        btn_about.setStyleSheet("background-color: #007acc; color: white; padding: 10px; border-radius: 6px;")
        btn_about.clicked.connect(self.show_about)
        layout.addWidget(btn_about, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setLayout(layout)

    def show_about(self):
        QMessageBox.information(self, "About", "Voice Box Voting System\nVersion 1.0\nDeveloped by: Your Team ✨")

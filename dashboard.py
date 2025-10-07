from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt

class DashboardPage(QWidget):
    def __init__(self, username):
        super().__init__()
        layout = QVBoxLayout()
        welcome = QLabel(f"🎉 Welcome, {username}!")
        welcome.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome.setStyleSheet("font-size: 22px; font-weight: bold;")
        layout.addWidget(welcome)

        info = QLabel("You can vote for your chosen candidate and view results here.")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info)
        self.setLayout(layout)

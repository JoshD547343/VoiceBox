# analytics_window.py
from PyQt6.QtWidgets import (
    QLabel, QTableWidget, QTableWidgetItem
)
from PyQt6.QtCore import Qt
from admin_dashboard import AdminDashboard


class AnalyticsWindow(AdminDashboard):
    def __init__(self, username, switch_to_login):
        super().__init__(username, switch_to_login)
        self.setWindowTitle("📈 Reports & Analytics")

        self.clear_content()

        # Title
        title = QLabel("📈 Reports & Analytics")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 10px;")
        self.content_layout.addWidget(title)

        # Summary table
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Election", "Total Voters", "Turnout %"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QHeaderView::section { background-color: #007acc; color: white; font-weight: bold; }
            QTableWidget { gridline-color: gray; font-size: 14px; }
        """)
        self.content_layout.addWidget(self.table)

        self.table.setColumnWidth(0, 300)
        self.table.setColumnWidth(1, 150)
        self.table.setColumnWidth(2, 150)

        # Example data
        self.add_row("2025 Student Council Election", "500", "85%")
        self.add_row("2024 Barangay Election", "1500", "78%")

    def add_row(self, election, total, turnout):
        row = self.table.rowCount()
        self.table.insertRow(row)
        for col, value in enumerate([election, total, turnout]):
            item = QTableWidgetItem(value)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, col, item)

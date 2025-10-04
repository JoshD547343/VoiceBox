# results_window.py
from PyQt6.QtWidgets import (
    QLabel, QPushButton, QTableWidget, QTableWidgetItem, QHBoxLayout, QMessageBox
)
from PyQt6.QtCore import Qt
from admin_dashboard import AdminDashboard


class ResultsWindow(AdminDashboard):
    def __init__(self, username, switch_to_login):
        super().__init__(username, switch_to_login)
        self.setWindowTitle("📊 Election Results")

        self.clear_content()

        # Title
        title = QLabel("📊 Election Results")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 10px;")
        self.content_layout.addWidget(title)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Election", "Candidate", "Votes"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QHeaderView::section { background-color: #007acc; color: white; font-weight: bold; }
            QTableWidget { gridline-color: gray; font-size: 14px; }
        """)
        self.content_layout.addWidget(self.table)

        self.table.setColumnWidth(0, 250)
        self.table.setColumnWidth(1, 250)
        self.table.setColumnWidth(2, 120)

        # Example results
        self.add_row("2025 Student Council Election", "Juan Dela Cruz", "230")
        self.add_row("2025 Student Council Election", "Maria Santos", "198")

        # Buttons
        btn_layout = QHBoxLayout()
        refresh_btn = QPushButton("🔄 Refresh")
        delete_btn = QPushButton("🗑 Delete Result")

        refresh_btn.clicked.connect(self.refresh_results)
        delete_btn.clicked.connect(self.delete_result)

        btn_layout.addWidget(refresh_btn)
        btn_layout.addWidget(delete_btn)
        self.content_layout.addLayout(btn_layout)

    def add_row(self, election, candidate, votes):
        row = self.table.rowCount()
        self.table.insertRow(row)
        for col, value in enumerate([election, candidate, votes]):
            item = QTableWidgetItem(value)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, col, item)

    def refresh_results(self):
        QMessageBox.information(self, "Refresh", "Results refreshed (placeholder).")

    def delete_result(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Delete Result", "Please select a result to delete.")
        else:
            self.table.removeRow(row)
            QMessageBox.information(self, "Delete Result", "Result deleted successfully!")

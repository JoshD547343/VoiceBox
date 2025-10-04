# manage_election.py
from PyQt6.QtWidgets import (
    QLabel, QPushButton, QMessageBox, QTableWidget, QTableWidgetItem,
    QHBoxLayout, QDialog, QVBoxLayout, QLineEdit, QComboBox, QDialogButtonBox
)
from PyQt6.QtCore import Qt
from admin_dashboard import AdminDashboard


class ManageElectionWindow(AdminDashboard):
    def __init__(self, username, switch_to_login):
        super().__init__(username, switch_to_login)
        self.setWindowTitle("🗳 Manage Elections")

        self.clear_content()

        # Title
        title = QLabel("🗳 Manage Elections")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 10px;")
        self.content_layout.addWidget(title)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Election ID", "Election Name", "Status"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QHeaderView::section { background-color: #007acc; color: white; font-weight: bold; }
            QTableWidget { gridline-color: gray; font-size: 14px; }
        """)
        self.content_layout.addWidget(self.table)

        # Make table look wide & neat
        self.table.setColumnWidth(0, 120)
        self.table.setColumnWidth(1, 300)
        self.table.setColumnWidth(2, 150)

        # Example data
        self.add_row("1", "2025 Student Council Election", "Open")
        self.add_row("2", "2024 Barangay Election", "Closed")

        # Buttons
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("➕ Add Election")
        edit_btn = QPushButton("✏️ Edit Election")
        delete_btn = QPushButton("🗑 Delete Election")

        add_btn.setMinimumWidth(120)
        edit_btn.setMinimumWidth(120)
        delete_btn.setMinimumWidth(120)

        add_btn.clicked.connect(self.add_election)
        edit_btn.clicked.connect(self.edit_election)
        delete_btn.clicked.connect(self.delete_election)

        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(delete_btn)
        self.content_layout.addLayout(btn_layout)

    def add_row(self, election_id, name, status):
        row = self.table.rowCount()
        self.table.insertRow(row)
        for col, value in enumerate([election_id, name, status]):
            item = QTableWidgetItem(value)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, col, item)

    # ========== CRUD FUNCTIONS ==========
    def add_election(self):
        dialog = ElectionDialog(self)
        if dialog.exec():
            election_id, name, status = dialog.get_data()
            self.add_row(election_id, name, status)

    def edit_election(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Edit Election", "Please select an election to edit.")
            return

        current_data = [
            self.table.item(row, 0).text(),
            self.table.item(row, 1).text(),
            self.table.item(row, 2).text()
        ]

        dialog = ElectionDialog(self, current_data)
        if dialog.exec():
            election_id, name, status = dialog.get_data()
            for col, value in enumerate([election_id, name, status]):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, col, item)

    def delete_election(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Delete Election", "Please select an election to delete.")
        else:
            self.table.removeRow(row)
            QMessageBox.information(self, "Delete Election", "Election deleted successfully!")


# ========== DIALOG ==========
class ElectionDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("Election Details")
        self.setFixedSize(400, 250)

        layout = QVBoxLayout(self)

        self.id_input = QLineEdit()
        self.id_input.setPlaceholderText("Election ID")
        self.id_input.setMinimumWidth(300)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Election Name")
        self.name_input.setMinimumWidth(300)

        self.status_input = QComboBox()
        self.status_input.addItems(["Open", "Closed", "Pending"])

        if data:
            self.id_input.setText(data[0])
            self.name_input.setText(data[1])
            self.status_input.setCurrentText(data[2])

        layout.addWidget(QLabel("Election ID:"))
        layout.addWidget(self.id_input)
        layout.addWidget(QLabel("Election Name:"))
        layout.addWidget(self.name_input)
        layout.addWidget(QLabel("Status:"))
        layout.addWidget(self.status_input)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self):
        return (
            self.id_input.text(),
            self.name_input.text(),
            self.status_input.currentText()
        )

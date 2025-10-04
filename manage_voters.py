# manage_voters.py
from PyQt6.QtWidgets import (
    QLabel, QPushButton, QMessageBox, QTableWidget, QTableWidgetItem,
    QHBoxLayout, QDialog, QVBoxLayout, QLineEdit, QComboBox, QDialogButtonBox
)
from PyQt6.QtCore import Qt
from admin_dashboard import AdminDashboard


class ManageVotersWindow(AdminDashboard):
    def __init__(self, username, switch_to_login):
        super().__init__(username, switch_to_login)
        self.setWindowTitle("🧑 Manage Voters")

        self.clear_content()

        # Title
        title = QLabel("🧑 Manage Voters")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 10px;")
        self.content_layout.addWidget(title)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Voter ID", "Full Name", "Year Level", "Status"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QHeaderView::section { background-color: #007acc; color: white; font-weight: bold; }
            QTableWidget { gridline-color: gray; font-size: 14px; }
        """)
        self.content_layout.addWidget(self.table)

        self.table.setColumnWidth(0, 100)
        self.table.setColumnWidth(1, 250)
        self.table.setColumnWidth(2, 150)
        self.table.setColumnWidth(3, 120)

        # Example data
        self.add_row("1", "Juan Dela Cruz", "3rd Year", "Active")
        self.add_row("2", "Maria Santos", "2nd Year", "Inactive")

        # Buttons
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("➕ Add Voter")
        edit_btn = QPushButton("✏️ Edit Voter")
        delete_btn = QPushButton("🗑 Delete Voter")

        add_btn.setMinimumWidth(120)
        edit_btn.setMinimumWidth(120)
        delete_btn.setMinimumWidth(120)

        add_btn.clicked.connect(self.add_voter)
        edit_btn.clicked.connect(self.edit_voter)
        delete_btn.clicked.connect(self.delete_voter)

        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(delete_btn)
        self.content_layout.addLayout(btn_layout)

    def add_row(self, voter_id, name, year, status):
        row = self.table.rowCount()
        self.table.insertRow(row)
        for col, value in enumerate([voter_id, name, year, status]):
            item = QTableWidgetItem(value)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, col, item)

    def add_voter(self):
        dialog = VoterDialog(self)
        if dialog.exec():
            self.add_row(*dialog.get_data())

    def edit_voter(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Edit Voter", "Please select a voter to edit.")
            return

        current_data = [self.table.item(row, c).text() for c in range(4)]
        dialog = VoterDialog(self, current_data)
        if dialog.exec():
            data = dialog.get_data()
            for col, value in enumerate(data):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, col, item)

    def delete_voter(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Delete Voter", "Please select a voter to delete.")
        else:
            self.table.removeRow(row)
            QMessageBox.information(self, "Delete Voter", "Voter deleted successfully!")


# ====== DIALOG ======
class VoterDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("Voter Details")
        self.setFixedSize(400, 300)

        layout = QVBoxLayout(self)

        self.id_input = QLineEdit()
        self.id_input.setPlaceholderText("Voter ID")
        self.id_input.setMinimumWidth(300)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Full Name")
        self.name_input.setMinimumWidth(300)

        self.year_input = QComboBox()
        self.year_input.addItems(["1st Year", "2nd Year", "3rd Year", "4th Year"])

        self.status_input = QComboBox()
        self.status_input.addItems(["Active", "Inactive"])

        if data:
            self.id_input.setText(data[0])
            self.name_input.setText(data[1])
            self.year_input.setCurrentText(data[2])
            self.status_input.setCurrentText(data[3])

        layout.addWidget(QLabel("Voter ID:"))
        layout.addWidget(self.id_input)
        layout.addWidget(QLabel("Full Name:"))
        layout.addWidget(self.name_input)
        layout.addWidget(QLabel("Year Level:"))
        layout.addWidget(self.year_input)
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
            self.year_input.currentText(),
            self.status_input.currentText()
        )

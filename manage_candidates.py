# manage_candidates.py
from PyQt6.QtWidgets import (
    QLabel, QPushButton, QMessageBox, QTableWidget, QTableWidgetItem,
    QHBoxLayout, QDialog, QVBoxLayout, QLineEdit, QComboBox, QDialogButtonBox
)
from PyQt6.QtCore import Qt
from admin_dashboard import AdminDashboard


class ManageCandidatesWindow(AdminDashboard):
    def __init__(self, username, switch_to_login):
        super().__init__(username, switch_to_login)
        self.setWindowTitle("👤 Manage Candidates")

        self.clear_content()

        # Title
        title = QLabel("👤 Manage Candidates")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 10px;")
        self.content_layout.addWidget(title)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Candidate ID", "Full Name", "Position", "Party"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QHeaderView::section { background-color: #007acc; color: white; font-weight: bold; }
            QTableWidget { gridline-color: gray; font-size: 14px; }
        """)
        self.content_layout.addWidget(self.table)

        self.table.setColumnWidth(0, 120)
        self.table.setColumnWidth(1, 250)
        self.table.setColumnWidth(2, 180)
        self.table.setColumnWidth(3, 180)

        # Example data
        self.add_row("C1", "Juan Dela Cruz", "President", "Party A")
        self.add_row("C2", "Maria Santos", "Vice President", "Party B")

        # Buttons
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("➕ Add Candidate")
        edit_btn = QPushButton("✏️ Edit Candidate")
        delete_btn = QPushButton("🗑 Delete Candidate")

        add_btn.setMinimumWidth(140)
        edit_btn.setMinimumWidth(140)
        delete_btn.setMinimumWidth(140)

        add_btn.clicked.connect(self.add_candidate)
        edit_btn.clicked.connect(self.edit_candidate)
        delete_btn.clicked.connect(self.delete_candidate)

        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(delete_btn)
        self.content_layout.addLayout(btn_layout)

    def add_row(self, cid, name, position, party):
        row = self.table.rowCount()
        self.table.insertRow(row)
        for col, value in enumerate([cid, name, position, party]):
            item = QTableWidgetItem(value)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, col, item)

    def add_candidate(self):
        dialog = CandidateDialog(self)
        if dialog.exec():
            self.add_row(*dialog.get_data())

    def edit_candidate(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Edit Candidate", "Please select a candidate to edit.")
            return

        current_data = [self.table.item(row, c).text() for c in range(4)]
        dialog = CandidateDialog(self, current_data)
        if dialog.exec():
            for col, value in enumerate(dialog.get_data()):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, col, item)

    def delete_candidate(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Delete Candidate", "Please select a candidate to delete.")
        else:
            self.table.removeRow(row)
            QMessageBox.information(self, "Delete Candidate", "Candidate deleted successfully!")


# ====== DIALOG ======
class CandidateDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("Candidate Details")
        self.setFixedSize(400, 300)

        layout = QVBoxLayout(self)

        self.id_input = QLineEdit()
        self.id_input.setPlaceholderText("Candidate ID")
        self.id_input.setMinimumWidth(300)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Full Name")
        self.name_input.setMinimumWidth(300)

        self.position_input = QComboBox()
        self.position_input.addItems(["President", "Vice President", "Secretary", "Treasurer", "Auditor"])

        self.party_input = QLineEdit()
        self.party_input.setPlaceholderText("Party")
        self.party_input.setMinimumWidth(300)

        if data:
            self.id_input.setText(data[0])
            self.name_input.setText(data[1])
            self.position_input.setCurrentText(data[2])
            self.party_input.setText(data[3])

        layout.addWidget(QLabel("Candidate ID:"))
        layout.addWidget(self.id_input)
        layout.addWidget(QLabel("Full Name:"))
        layout.addWidget(self.name_input)
        layout.addWidget(QLabel("Position:"))
        layout.addWidget(self.position_input)
        layout.addWidget(QLabel("Party:"))
        layout.addWidget(self.party_input)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self):
        return (
            self.id_input.text(),
            self.name_input.text(),
            self.position_input.currentText(),
            self.party_input.text()
        )

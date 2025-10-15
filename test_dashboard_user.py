import sys
import mysql.connector
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "voice_box"
}

def get_connection():
    """Return a MySQL connection or None on failure."""
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as e:
        QMessageBox.critical(None, "Database Error", str(e))
        return None


class UserDashboard(QWidget):
    def __init__(self, username):
        super().__init__()
        self.username = username
        self.setWindowTitle(f"Voice Box - {username}'s Dashboard")
        self.setGeometry(80, 60, 1200, 760)

        # Main layout
        self.main_layout = QHBoxLayout(self)

        # Sidebar
        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(260)
        self.sidebar.setStyleSheet("background-color: #3498DB;")
        sidebar_layout = QVBoxLayout(self.sidebar)

        title = QLabel("USER PANEL")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: white; font-weight: bold; font-size: 18px; padding: 10px;")
        sidebar_layout.addWidget(title)

        # Buttons
        buttons = [
            ("🏠 Dashboard", self.show_dashboard),
            ("🧑 Candidates", self.show_candidates),
            ("🗳 Cast Vote", self.show_cast_vote),
            ("🚪 Logout", self.logout)
        ]
        for text, func in buttons:
            btn = QPushButton(text)
            btn.setStyleSheet("""
                QPushButton {
                    color: white;
                    background: transparent;
                    border: none;
                    padding: 12px;
                    text-align: left;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background-color: rgba(255, 255, 255, 0.08);
                }
            """)
            btn.clicked.connect(func)
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()
        self.main_layout.addWidget(self.sidebar)

        # Content area
        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        self.content.setStyleSheet("background-color: #ECF0F1; padding: 12px;")
        self.main_layout.addWidget(self.content, 1)

        self.show_dashboard()

    def clear_content(self):
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def show_dashboard(self):
        self.clear_content()
        title = QLabel(f"Welcome, {self.username}!")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        title.setStyleSheet("color: #2C3E50; margin-bottom: 20px;")
        self.content_layout.addWidget(title)

        subtitle = QLabel("Here is a summary of the current election status.")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setFont(QFont("Segoe UI", 14))
        subtitle.setStyleSheet("color: #34495E; margin-bottom: 30px;")
        self.content_layout.addWidget(subtitle)

        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            # Changed 'id' to 'candidates_id' in candidates table
            cur.execute("SELECT COUNT(*) FROM candidates")
            total_candidates = cur.fetchone()[0]
            # Changed 'id' to 'elections_id' in elections table, using new column election status filtering
            cur.execute("SELECT COUNT(*) FROM elections WHERE status IN ('active', 'upcoming')")
            total_elections = cur.fetchone()[0]
        except mysql.connector.Error as e:
            QMessageBox.warning(self, "Error", str(e))
            return
        finally:
            conn.close()

        table = QTableWidget()
        table.setColumnCount(2)
        table.setRowCount(2)
        table.setHorizontalHeaderLabels(["Metric", "Count"])
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        table.horizontalHeader().setSectionResizeMode(1, table.horizontalHeader().ResizeMode.Stretch)
        table.setStyleSheet("""
            QTableWidget {
                font-size: 16px;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background-color: #FFFFFF;
                border: 1px solid #BDC3C7;
                border-radius: 8px;
                gridline-color: #DCE3E8;
            }
            QHeaderView::section {
                background-color: #2980B9;
                color: white;
                font-weight: bold;
                font-size: 20px;
                padding: 20px;
                border: none;
            }
            QTableWidget::item {
                padding: 12px 15px;
                border-bottom: 1px solid #ECEFF1;
            }
            QTableWidget::item:hover {
                background-color: #F2F9FF;
            }
        """)

        # ✅ Fix header height visibility
        header = table.horizontalHeader()
        header.setMinimumHeight(55)  # make header tall enough
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        items = ["Total Candidates", "Active / Upcoming Elections"]
        counts = [str(total_candidates), str(total_elections)]

        for row, (item, count) in enumerate(zip(items, counts)):
            item_cell = QTableWidgetItem(item)
            count_cell = QTableWidgetItem(count)
            item_cell.setFlags(Qt.ItemFlag.ItemIsEnabled)
            count_cell.setFlags(Qt.ItemFlag.ItemIsEnabled)
            table.setItem(row, 0, item_cell)
            table.setItem(row, 1, count_cell)

        self.content_layout.addWidget(table)

    def show_candidates(self):
        self.clear_content()
        header = QLabel("🧑 Candidate List")
        header.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        header.setStyleSheet("color: #2C3E50; margin-bottom: 15px;")
        self.content_layout.addWidget(header)

        table = QTableWidget()
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        table.setStyleSheet("""
            QTableWidget {
                font-size: 14px;
                background-color: white;
                gridline-color: #ddd;
            }
            QHeaderView::section {
                background-color: #3498DB;
                color: white;
                font-weight: bold;
                padding: 10px;
                font-size: 18px;
            }
            QTableWidget::item {
                padding: 8px 10px;
            }
        """)
        table.setMinimumHeight(350)
        self.content_layout.addWidget(table)

        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            # Updated to select candidates_id instead of id
            cur.execute("SELECT candidates_id, full_name, position, party FROM candidates ORDER BY position, full_name")
            rows = cur.fetchall()
        except mysql.connector.Error as e:
            QMessageBox.warning(self, "Error", str(e))
            rows = []
        finally:
            conn.close()

        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["ID", "Full Name", "Position", "Party"])
        table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(str(val)))

        header = table.horizontalHeader()
        header.setMinimumHeight(50)
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        for i in range(4):
            header.setSectionResizeMode(i, header.ResizeMode.Stretch)

        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

    def show_cast_vote(self):
        self.clear_content()
        header = QLabel("🗳 Cast Your Vote")
        header.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        header.setStyleSheet("color: #2C3E50; margin-bottom: 15px;")
        self.content_layout.addWidget(header)

        self.vote_table = QTableWidget()
        self.vote_table.setAlternatingRowColors(True)
        self.vote_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.vote_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.vote_table.setStyleSheet("""
            QTableWidget {
                font-size: 14px;
                background-color: white;
                gridline-color: #ddd;
            }
            QHeaderView::section {
                background-color: #3498DB;
                color: white;
                font-weight: bold;
                padding: 14px;
                font-size: 20px;
            }
            QTableWidget::item {
                padding: 8px 10px;
            }
        """)
        self.vote_table.setMinimumHeight(350)
        self.content_layout.addWidget(self.vote_table)

        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            # Use candidates_id instead of id for candidates
            cur.execute("SELECT candidates_id, full_name, position, party FROM candidates ORDER BY position, full_name")
            rows = cur.fetchall()
        except mysql.connector.Error as e:
            QMessageBox.warning(self, "Error", str(e))
            rows = []
        finally:
            conn.close()

        self.vote_table.setColumnCount(4)
        self.vote_table.setHorizontalHeaderLabels(["ID", "Full Name", "Position", "Party"])
        self.vote_table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, val in enumerate(row):
                self.vote_table.setItem(r, c, QTableWidgetItem(str(val)))

        header = self.vote_table.horizontalHeader()
        header.setMinimumHeight(55)  # ✅ fix: make header taller
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        for i in range(4):
            header.setSectionResizeMode(i, header.ResizeMode.Stretch)

        self.vote_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        # Cast Vote button
        vote_btn = QPushButton("✅ Cast Selected Vote")
        vote_btn.setFixedHeight(40)
        vote_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498DB;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 15px;
            }
            QPushButton:hover {
                background-color: #2980B9;
            }
        """)
        self.content_layout.addWidget(vote_btn)
        vote_btn.clicked.connect(self.cast_selected_vote)

    def cast_selected_vote(self):
        row = self.vote_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Select Candidate", "Please select a candidate to vote for.")
            return

        # Use candidates_id column name instead of id
        candidate_id = int(self.vote_table.item(row, 0).text())
        confirm = QMessageBox.question(
            self, "Confirm Vote", "Are you sure you want to cast your vote for this candidate?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return

        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            # Adjust votes table to use any needed foreign key fields - assuming username is still the same
            cur.execute("""
                INSERT INTO votes (username, candidates_id, vote_time)
                VALUES (%s, %s, %s)
            """, (self.username, candidate_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            conn.commit()
            QMessageBox.information(self, "Success", "Your vote has been recorded!")
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "Error", f"Failed to record vote:\n{e}")
        finally:
            conn.close()

    def logout(self):
        confirm = QMessageBox.question(self, "Logout", "Do you really want to log out?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if confirm == QMessageBox.StandardButton.Yes:
            self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = UserDashboard("testuser")
    window.show()
    sys.exit(app.exec())

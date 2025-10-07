from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem
from database import connect_db

class ViewResultWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("View Election Results")
        self.resize(800, 600)

        layout = QVBoxLayout()
        title = QLabel("📈 Election Results")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 20px;")
        layout.addWidget(title)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Candidate", "Position", "Votes"])
        layout.addWidget(self.table)

        self.load_results()
        self.setLayout(layout)

    def load_results(self):
        conn = connect_db(self)
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT c.name, c.position, COUNT(v.id) AS vote_count
                FROM candidates c
                LEFT JOIN votes v ON c.id = v.candidate_id
                GROUP BY c.id
                ORDER BY vote_count DESC
            """)
            results = cursor.fetchall()

            self.table.setRowCount(len(results))
            for row, data in enumerate(results):
                for col, value in enumerate(data):
                    self.table.setItem(row, col, QTableWidgetItem(str(value)))
            conn.close()

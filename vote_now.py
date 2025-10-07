from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QComboBox, QMessageBox
from database import connect_db

class VoteNowWindow(QWidget):
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.setWindowTitle("Vote Now")
        self.resize(800, 600)

        layout = QVBoxLayout()

        self.title = QLabel("🗳️ Cast Your Vote")
        self.title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 20px;")
        layout.addWidget(self.title)

        # --- Election selector ---
        self.election_box = QComboBox()
        self.load_elections()
        layout.addWidget(self.election_box)

        # --- Candidate selector ---
        self.candidate_box = QComboBox()
        self.load_candidates()
        layout.addWidget(self.candidate_box)

        # --- Vote button ---
        vote_btn = QPushButton("Submit Vote")
        vote_btn.setStyleSheet("background-color: #0078D7; color: white; padding: 10px; font-weight: bold; border-radius: 6px;")
        vote_btn.clicked.connect(self.submit_vote)
        layout.addWidget(vote_btn)

        self.setLayout(layout)

    def load_elections(self):
        """Fetch active elections"""
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, title FROM elections WHERE status='ongoing'")
            elections = cursor.fetchall()
            for e in elections:
                self.election_box.addItem(e[1], e[0])
            conn.close()

    def load_candidates(self):
        """Fetch all candidates"""
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM candidates")
            candidates = cursor.fetchall()
            for c in candidates:
                self.candidate_box.addItem(c[1], c[0])
            conn.close()

    def submit_vote(self):
        """Submit the user's vote into the database"""
        election_id = self.election_box.currentData()
        candidate_id = self.candidate_box.currentData()

        conn = get_connection()
        if conn:
            try:
                cursor = conn.cursor()

                # Check if user already voted
                cursor.execute("SELECT * FROM votes WHERE user_id=%s AND election_id=%s", (self.user_id, election_id))
                existing_vote = cursor.fetchone()

                if existing_vote:
                    QMessageBox.warning(self, "Already Voted", "You have already voted in this election!")
                    conn.close()
                    return

                # Insert new vote
                cursor.execute(
                    "INSERT INTO votes (user_id, candidate_id, election_id) VALUES (%s, %s, %s)",
                    (self.user_id, candidate_id, election_id)
                )
                conn.commit()
                QMessageBox.information(self, "Success", "Your vote has been recorded successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to submit vote:\n{e}")
            finally:
                conn.close()

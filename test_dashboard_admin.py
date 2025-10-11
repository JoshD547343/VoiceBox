import sys
import mysql.connector
from PyQt6.QtWidgets import (
    QApplication, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox, QLineEdit, QDialog,
    QFormLayout, QComboBox, QDateEdit, QTextEdit, QHeaderView, QHBoxLayout as QH,
    QSpacerItem, QSizePolicy
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
import matplotlib.pyplot as plt

# Shared DB config (matches user dashboard)
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "voice_box"
}

def get_connection():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as e:
        QMessageBox.critical(None, "DB Error", f"Could not connect to DB:\n{e}")
        return None


# ---------- Record dialog (vertical form) ----------
class RecordDialog(QDialog):
    def __init__(self, table_name, desc_cols, values=None, mode="add", parent=None):
        super().__init__(parent)
        self.table = table_name
        self.desc = desc_cols
        self.values = values or {}
        self.mode = mode
        self.setWindowTitle(f"{'Edit' if mode=='edit' else 'Add'} - {table_name}")
        self.inputs = {}
        self.build_ui()

    def build_ui(self):
        layout = QFormLayout()
        for col in self.desc:
            name = col["Field"]
            typ = col["Type"]
            extra = (col.get("Extra") or "").lower()
            if name.lower() == "password":
                continue
            if self.mode == "add" and ("auto_increment" in extra or name.lower() == "created_at"):
                continue

            widget = None
            if typ.startswith("enum"):
                opts = typ[5:-1].split(",")
                opts = [o.strip().strip("'").strip('"') for o in opts]
                combo = QComboBox()
                combo.addItems(opts)
                widget = combo
            elif "date" in typ and not typ.startswith("timestamp"):
                dateedit = QDateEdit()
                dateedit.setCalendarPopup(True)
                dateedit.setDisplayFormat("yyyy-MM-dd")
                widget = dateedit
            elif typ.startswith("text"):
                widget = QTextEdit()
            else:
                widget = QLineEdit()

            if self.mode == "edit" and name in self.values and self.values[name] is not None:
                val = self.values[name]
                if isinstance(widget, QDateEdit):
                    try:
                        widget.setDate(QDate.fromString(str(val), "yyyy-MM-dd"))
                    except Exception:
                        pass
                elif isinstance(widget, QTextEdit):
                    widget.setPlainText(str(val))
                elif isinstance(widget, QComboBox):
                    idx = widget.findText(str(val))
                    if idx >= 0:
                        widget.setCurrentIndex(idx)
                else:
                    widget.setText(str(val))

            if self.mode == "edit" and name.lower() in ("id", "created_at"):
                if isinstance(widget, QLineEdit):
                    widget.setReadOnly(True)
                elif isinstance(widget, QDateEdit):
                    widget.setDisabled(True)
                elif isinstance(widget, QComboBox):
                    widget.setDisabled(True)
                elif isinstance(widget, QTextEdit):
                    widget.setReadOnly(True)

            self.inputs[name] = widget
            label = QLabel(name.replace("_", " ").capitalize())
            label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
            layout.addRow(label)
            layout.addRow(widget)

        btn_box = QH()
        save = QPushButton("Save")
        cancel = QPushButton("Cancel")
        save.clicked.connect(self.accept)
        cancel.clicked.connect(self.reject)
        btn_box.addWidget(save)
        btn_box.addWidget(cancel)
        layout.addRow(btn_box)
        self.setLayout(layout)

    def get_data(self):
        data = {}
        for name, widget in self.inputs.items():
            if isinstance(widget, QLineEdit):
                data[name] = widget.text().strip()
            elif isinstance(widget, QComboBox):
                data[name] = widget.currentText()
            elif isinstance(widget, QDateEdit):
                data[name] = widget.date().toString("yyyy-MM-dd")
            elif isinstance(widget, QTextEdit):
                data[name] = widget.toPlainText()
            else:
                try:
                    data[name] = widget.text()
                except Exception:
                    data[name] = None
        return data


# ---------- Admin Dashboard ----------
class AdminDashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Voice Box - Admin Dashboard")
        self.setGeometry(80, 60, 1200, 760)

        main = QHBoxLayout(self)

        # Sidebar (blue)
        sidebar_widget = QWidget()
        sidebar_layout = QVBoxLayout(sidebar_widget)
        sidebar_widget.setStyleSheet("background-color: #3498DB;")
        sidebar_widget.setFixedWidth(260)

        title = QLabel("ADMIN PANEL")
        title.setStyleSheet("color: white; font-weight: bold; font-size: 18px; padding:10px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(title)

        btn_specs = [
            ("🏠 Dashboard", self.show_dashboard),
            ("👥 Manage Users", lambda: self.load_section("users")),
            ("🧑 Manage Candidates", lambda: self.load_section("candidates")),
            ("🗳 Manage Elections", lambda: self.load_section("elections")),
            ("📊 Voter Results", self.show_results),
            ("📈 Reports/Analytics", self.show_reports),
            ("🚪 Logout", self.logout)
        ]
        for text, fn in btn_specs:
            b = QPushButton(text)
            b.setStyleSheet(
                "QPushButton { color: white; background: transparent; border: none; padding:12px; text-align:left; font-size:14px; }"
                "QPushButton:hover { background-color: rgba(255,255,255,0.08); }"
            )
            b.clicked.connect(fn)
            sidebar_layout.addWidget(b)

        sidebar_layout.addStretch()
        main.addWidget(sidebar_widget)

        # Content area (white-ish)
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_widget.setStyleSheet("background-color: #ECF0F1; padding:12px;")
        main.addWidget(self.content_widget, 1)

        self.current_table = None
        self.current_desc = None
        self.pk_column = None

        self.show_dashboard()

    def clear_content(self):
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                self.clear_layout(item.layout())

    def clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                self.clear_layout(item.layout())

    def describe_table(self, table):
        conn = get_connection()
        if not conn:
            return []
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(f"DESCRIBE `{table}`")
            desc = cur.fetchall()
            return desc
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "DB Error", f"DESCRIBE failed: {e}")
            return []
        finally:
            conn.close()

    def detect_pk(self, desc):
        for col in desc:
            if col.get("Key") == "PRI":
                return col["Field"]
        for col in desc:
            if col["Field"].lower() == "id":
                return col["Field"]
        return None

    def show_dashboard(self):
        self.clear_content()
        title = QLabel("Dashboard Overview")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        self.content_layout.addWidget(title)

        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM users")
            users = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM elections")
            elections = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM candidates")
            candidates = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM votes")
            votes = cur.fetchone()[0]
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "DB Error", f"Failed to fetch counts: {e}")
            return
        finally:
            conn.close()

        table = QTableWidget()
        table.setColumnCount(2)
        table.setRowCount(4)
        table.setHorizontalHeaderLabels(["Item", "Count"])
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        table.setStyleSheet("""
            QTableWidget {
                font-size: 14px;
                background-color: white;
            }
            QHeaderView::section {
                background-color: #3498DB;
                color: white;
                font-weight: bold;
                font-size: 14px;
                padding: 6px;
            }
            QTableWidget::item {
                padding: 8px;
            }
        """)

        items = ["Total Users", "Total Elections", "Total Candidates", "Total Votes"]
        counts = [users, elections, candidates, votes]

        for row, (item, count) in enumerate(zip(items, counts)):
            item_cell = QTableWidgetItem(item)
            count_cell = QTableWidgetItem(str(count))
            item_cell.setFlags(Qt.ItemFlag.ItemIsEnabled)
            count_cell.setFlags(Qt.ItemFlag.ItemIsEnabled)
            table.setItem(row, 0, item_cell)
            table.setItem(row, 1, count_cell)

        self.content_layout.addWidget(table)

    def load_section(self, table_name):
        self.clear_content()
        self.current_table = table_name
        desc = self.describe_table(table_name)
        if not desc:
            return
        self.current_desc = desc
        self.pk_column = self.detect_pk(desc)

        title = QLabel(f"Manage {table_name.capitalize()}")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        self.content_layout.addWidget(title)

        toolbar_layout = QHBoxLayout()
        search_input = QLineEdit()
        search_input.setPlaceholderText("Search...")
        search_input.setFixedWidth(300)
        toolbar_layout.addWidget(search_input)
        toolbar_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))

        btn_add = QPushButton("➕ Add")
        btn_edit = QPushButton("✏️ Edit")
        btn_delete = QPushButton("🗑 Delete")
        btn_refresh = QPushButton("🔄 Refresh")
        for b in (btn_add, btn_edit, btn_delete, btn_refresh):
            b.setFixedHeight(34)
            b.setStyleSheet("padding:6px; font-weight:bold;")
            toolbar_layout.addWidget(b)

        self.content_layout.addLayout(toolbar_layout)

        self.table = QTableWidget()
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.content_layout.addWidget(self.table)

        btn_add.clicked.connect(self.add_record)
        btn_edit.clicked.connect(self.edit_record)
        btn_delete.clicked.connect(self.delete_record)
        btn_refresh.clicked.connect(self.refresh_table)
        search_input.textChanged.connect(lambda txt: self.filter_table(txt))

        self.refresh_table()

    def refresh_table(self):
        if not self.current_table or not self.current_desc:
            return
        display_cols = [c["Field"] for c in self.current_desc if c["Field"].lower() != "password"]
        cols_join = ", ".join([f"`{c}`" for c in display_cols])
        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            cur.execute(f"SELECT {cols_join} FROM `{self.current_table}`")
            rows = cur.fetchall()
            self.table.clear()
            self.table.setColumnCount(len(display_cols))
            self.table.setHorizontalHeaderLabels([col.replace("_", " ").capitalize() for col in display_cols])
            self.table.setRowCount(len(rows))
            for r, row in enumerate(rows):
                for c, val in enumerate(row):
                    self.table.setItem(r, c, QTableWidgetItem("" if val is None else str(val)))
            self.table.resizeRowsToContents()
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "DB Error", f"Failed to load table:\n{e}")
        finally:
            conn.close()

    def filter_table(self, text):
        if not hasattr(self, "table"):
            return
        txt = text.lower()
        for r in range(self.table.rowCount()):
            match = False
            for c in range(self.table.columnCount()):
                item = self.table.item(r, c)
                if item and txt in item.text().lower():
                    match = True
                    break
            self.table.setRowHidden(r, not match)

    def add_record(self):
        desc = self.current_desc
        add_fields = []
        for col in desc:
            name = col["Field"]
            extra = (col.get("Extra") or "").lower()
            if name.lower() == "password":
                continue
            if "auto_increment" in extra or name.lower() == "created_at":
                continue
            add_fields.append(col)
        dlg = RecordDialog(self.current_table, add_fields, values=None, mode="add", parent=self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        data = dlg.get_data()
        cols = list(data.keys())
        vals = [data[c] if data[c] != "" else None for c in cols]
        placeholders = ", ".join(["%s"] * len(cols))
        colnames = ", ".join([f"`{c}`" for c in cols])
        sql = f"INSERT INTO `{self.current_table}` ({colnames}) VALUES ({placeholders})"
        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            cur.execute(sql, vals)
            conn.commit()
            QMessageBox.information(self, "Success", "Record added.")
            self.refresh_table()
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "DB Error", f"Failed to add record:\n{e}")
        finally:
            conn.close()

    def edit_record(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Select", "Please select a row to edit.")
            return
        pk = self.pk_column
        desc = self.current_desc
        display_cols = [c["Field"] for c in desc if c["Field"].lower() != "password"]
        try:
            pk_idx = display_cols.index(pk)
        except ValueError:
            pk_idx = 0
        pk_item = self.table.item(row, pk_idx)
        if not pk_item:
            QMessageBox.warning(self, "Error", "Could not determine record id.")
            return
        record_id = pk_item.text()

        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(f"SELECT * FROM `{self.current_table}` WHERE `{self.pk_column}` = %s", (record_id,))
            rec = cur.fetchone()
            if not rec:
                QMessageBox.critical(self, "Error", "Record not found.")
                return
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "DB Error", f"Failed to fetch record:\n{e}")
            return
        finally:
            conn.close()

        edit_desc = [c for c in desc if c["Field"].lower() not in ("id", "created_at", "password")]
        dlg = RecordDialog(self.current_table, edit_desc, values=rec, mode="edit", parent=self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        data = dlg.get_data()
        set_parts = ", ".join([f"`{k}`=%s" for k in data.keys()])
        vals = [data[k] if data[k] != "" else None for k in data.keys()]
        vals.append(record_id)
        sql = f"UPDATE `{self.current_table}` SET {set_parts} WHERE `{self.pk_column}` = %s"

        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            cur.execute(sql, vals)
            conn.commit()
            QMessageBox.information(self, "Success", "Record updated.")
            self.refresh_table()
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "DB Error", f"Failed to update record:\n{e}")
        finally:
            conn.close()

    def delete_record(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Select", "Please select a row to delete.")
            return
        desc = self.current_desc
        display_cols = [c["Field"] for c in desc if c["Field"].lower() != "password"]
        try:
            pk_idx = display_cols.index(self.pk_column)
        except ValueError:
            pk_idx = 0
        pk_item = self.table.item(row, pk_idx)
        if not pk_item:
            QMessageBox.warning(self, "Error", "Cannot determine record id.")
            return
        record_id = pk_item.text()
        reply = QMessageBox.question(self, "Confirm", f"Delete record {record_id} from {self.current_table}?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply != QMessageBox.StandardButton.Yes:
            return
        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            cur.execute(f"DELETE FROM `{self.current_table}` WHERE `{self.pk_column}` = %s", (record_id,))
            conn.commit()
            QMessageBox.information(self, "Deleted", "Record deleted.")
            self.refresh_table()
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "DB Error", f"Failed to delete record:\n{e}")
        finally:
            conn.close()

    def show_results(self):
        self.clear_content()
        title = QLabel("Voter Results")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        self.content_layout.addWidget(title)

        search_input = QLineEdit()
        search_input.setPlaceholderText("Filter candidates...")
        search_input.setFixedWidth(300)
        self.content_layout.addWidget(search_input)

        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT e.title AS election, c.full_name AS candidate, c.position AS position, COUNT(v.id) AS votes
                FROM candidates c
                LEFT JOIN elections e ON c.election_id = e.id
                LEFT JOIN votes v ON c.id = v.candidate_id
                GROUP BY c.id
                ORDER BY votes DESC
            """)
            rows = cur.fetchall()
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "DB Error", f"Failed to fetch results:\n{e}")
            return
        finally:
            conn.close()

        if not rows:
            self.content_layout.addWidget(QLabel("No results found."))
            return

        table = QTableWidget()
        cols = list(rows[0].keys())
        table.setColumnCount(len(cols))
        table.setHorizontalHeaderLabels([c.replace("_", " ").capitalize() for c in cols])
        table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, key in enumerate(cols):
                table.setItem(r, c, QTableWidgetItem("" if row[key] is None else str(row[key])))
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSortingEnabled(True)
        self.content_layout.addWidget(table)

        def filter_table(text):
            text = text.lower()
            for r in range(table.rowCount()):
                visible = False
                for c in range(table.columnCount()):
                    item = table.item(r, c)
                    if item and text in item.text().lower():
                        visible = True
                        break
                table.setRowHidden(r, not visible)

        search_input.textChanged.connect(filter_table)

        btn_chart = QPushButton("📊 Show Vote Distribution Chart")
        btn_chart.setFixedHeight(36)
        self.content_layout.addWidget(btn_chart)

        def show_chart():
            import matplotlib.pyplot as plt
            names = [r["candidate"] for r in rows]
            votes = [r["votes"] for r in rows]

            plt.figure(figsize=(10, 5))
            plt.bar(names, votes, color='dodgerblue')
            plt.xticks(rotation=45, ha='right')
            plt.title('Votes Per Candidate')
            plt.ylabel('Number of Votes')
            plt.tight_layout()
            plt.show()

        btn_chart.clicked.connect(show_chart)

    def show_reports(self):
        self.clear_content()
        title = QLabel("Reports & Analytics")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        self.content_layout.addWidget(title)

        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor(dictionary=True)
            # Fetch dynamically correct vote counts from votes table joined with candidates
            cur.execute("""
                SELECT c.full_name, COUNT(v.id) AS votes, c.position
                FROM candidates c
                LEFT JOIN votes v ON c.id = v.candidate_id
                GROUP BY c.id
                ORDER BY votes DESC
            """)
            cand = cur.fetchall()
            # Election status counts
            cur.execute("SELECT status, COUNT(*) AS count FROM elections GROUP BY status")
            stat = cur.fetchall()

            # Winners per position
            positions = ['President', 'Vice President', 'Secretary', 'Treasurer']
            winners = {}
            for pos in positions:
                cur.execute("""
                    SELECT c.full_name, COUNT(v.id) AS votes
                    FROM candidates c
                    LEFT JOIN votes v ON c.id = v.candidate_id
                    WHERE c.position = %s
                    GROUP BY c.id
                    ORDER BY votes DESC
                    LIMIT 1
                """, (pos,))
                res = cur.fetchone()
                if res:
                    winners[pos] = res
                else:
                    winners[pos] = {"full_name": "N/A", "votes": 0}
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "DB Error", f"Failed to fetch report data:\n{e}")
            return
        finally:
            conn.close()

        # Show winners table
        winner_table = QTableWidget()
        winner_table.setColumnCount(3)
        winner_table.setRowCount(len(positions))
        winner_table.setHorizontalHeaderLabels(["Position", "Winner", "Votes"])
        winner_table.verticalHeader().setVisible(False)
        winner_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        winner_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        for row, pos in enumerate(positions):
            winner = winners[pos]
            winner_table.setItem(row, 0, QTableWidgetItem(pos))
            winner_table.setItem(row, 1, QTableWidgetItem(winner.get("full_name", "N/A")))
            winner_table.setItem(row, 2, QTableWidgetItem(str(winner.get("votes", 0))))

        self.content_layout.addWidget(QLabel("Winning Candidates per Position:"))
        self.content_layout.addWidget(winner_table)

        # Position-wise votes bar chart
        if cand:
            pos_votes = {}
            for row in cand:
                pos_votes[row["position"]] = pos_votes.get(row["position"], 0) + (row["votes"] or 0)
            pos_labels = list(pos_votes.keys())
            pos_counts = list(pos_votes.values())

            plt.figure(figsize=(8, 4))
            plt.bar(pos_labels, pos_counts, color="dodgerblue")
            plt.title("Total Votes per Position")
            plt.xlabel("Position")
            plt.ylabel("Total Votes")
            plt.xticks(rotation=45, ha="right")
            plt.tight_layout()
            plt.show()
        else:
            QMessageBox.information(self, "Reports", "No candidate data for charts.")

        # Votes per candidate bar chart
        if cand:
            names = [r["full_name"] for r in cand]
            votes = [r["votes"] or 0 for r in cand]
            plt.figure(figsize=(8, 4))
            plt.bar(names, votes)
            plt.title("Votes per Candidate")
            plt.xticks(rotation=45, ha="right")
            plt.tight_layout()
            plt.show()

        # Election status pie chart
        if stat:
            labels = [r["status"] for r in stat]
            counts = [r["count"] for r in stat]
            plt.figure(figsize=(6, 6))
            plt.pie(counts, labels=labels, autopct="%1.1f%%")
            plt.title("Elections by Status")
            plt.show()

    def logout(self):
        reply = QMessageBox.question(self, "Logout", "Return to login?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply != QMessageBox.StandardButton.Yes:
            return
        try:
            import test_login
            if hasattr(test_login, "LoginWindow"):
                self.close()
                login = test_login.LoginWindow()
                login.show()
                return
        except Exception:
            pass
        self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = AdminDashboard()
    win.show()
    sys.exit(app.exec())

import sys
import mysql.connector
from PyQt6.QtWidgets import (
    QApplication, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox, QLineEdit, QDialog,
    QFormLayout, QComboBox, QDateEdit, QTextEdit, QHeaderView, QHBoxLayout as QH,
    QSpacerItem, QSizePolicy
)
from PyQt6.QtCore import Qt, QDate, QTimer, QDateTime
from PyQt6.QtGui import QFont
import matplotlib

matplotlib.use('QtAgg')
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import datetime
from datetime import datetime as dt, timedelta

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


def get_table_fields(table_name):
    conn = get_connection()
    if not conn:
        return []
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(f"DESCRIBE `{table_name}`")
        desc = cur.fetchall()
        return [row["Field"] for row in desc]
    except Exception:
        return []
    finally:
        conn.close()


def choose_id_field(fields, prefer=None):
    if not fields:
        return None
    if prefer and prefer in fields:
        return prefer
    for f in fields:
        if f.lower() == "id":
            return f
    for f in fields:
        if f.lower().endswith("_id"):
            return f
    return fields[0]


class RecordDialog(QDialog):
    def __init__(self, table_name, desc_cols, values=None, mode="add", parent=None):
        super().__init__(parent)
        self.table = table_name
        self.desc = desc_cols
        self.values = values or {}
        self.mode = mode
        self.setWindowTitle(f"{'Edit' if mode == 'edit' else 'Add'} - {table_name}")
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


class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=6, height=3, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = fig.add_subplot(111)
        super().__init__(fig)
        self.setParent(parent)


class AdminDashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Voice Box - Admin Dashboard")
        self.setGeometry(80, 60, 1200, 760)

        main = QHBoxLayout(self)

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

        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_widget.setStyleSheet("background-color: #ECF0F1; padding:12px;")
        main.addWidget(right_widget, 1)

        header = QHBoxLayout()
        self.header_title = QLabel("Voice Box - Admin Dashboard")
        self.header_title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        header.addWidget(self.header_title)
        header.addStretch()
        self.datetime_label = QLabel()
        self.datetime_label.setFont(QFont("Arial", 10))
        self.datetime_label.setStyleSheet("color: #555;")
        header.addWidget(self.datetime_label)

        right_layout.addLayout(header)

        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_widget.setStyleSheet("background-color: #ECF0F1;")
        right_layout.addWidget(self.content_widget, 1)

        self.note_label = QLabel("Ready")
        self.note_label.setStyleSheet("color:#333; padding:6px;")
        right_layout.addWidget(self.note_label)

        self.current_table = None
        self.current_desc = None
        self.pk_column = None

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_datetime)
        self.timer.start(1000)
        self.update_datetime()

        # Run cleanup of old elections on start
        self.cleanup_old_elections()

        self.show_dashboard()

    def cleanup_old_elections(self):
        # Data retention: Delete elections ended more than 1 year ago
        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            cur.execute("""
                DELETE FROM elections
                WHERE end_date < DATE_SUB(CURDATE(), INTERVAL 1 YEAR)
            """)
            conn.commit()
            count = cur.rowcount
            if count > 0:
                self.note_label.setText(
                    f"Data retention cleanup: Deleted {count} elections older than 1 year after end_date.")
            else:
                self.note_label.setText("Data retention cleanup: No elections older than 1 year to delete.")
        except mysql.connector.Error as e:
            QMessageBox.warning(self, "Data Retention Cleanup Failed", f"Error deleting old elections:\n{e}")
        finally:
            conn.close()

    def update_datetime(self):
        now = QDateTime.currentDateTime()
        self.datetime_label.setText(now.toString("dddd, MMM d, yyyy hh:mm:ss AP"))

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
            field = col["Field"].lower()
            if field.endswith("_id"):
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
        table.setHorizontalHeaderLabels(["ITEM", "COUNT"])
        table.verticalHeader().setVisible(True)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        header = table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setStretchLastSection(True)
        table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                font-size: 15px;
                gridline-color: #ccc;
                alternate-background-color: #f9f9f9;
            }
            QHeaderView::section {
                background-color: #3498DB;
                color: white;
                font-weight: bold;
                font-size: 15px;
                padding: 10px;
                border: none;
            }
            QTableWidget::item {
                padding: 10px;
            }
        """)
        items = ["Total Users", "Total Elections", "Total Candidates", "Total Votes"]
        counts = [users, elections, candidates, votes]

        for row, (item_text, count_val) in enumerate(zip(items, counts)):
            item = QTableWidgetItem(item_text)
            count = QTableWidgetItem(str(count_val))
            count.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item.setFlags(Qt.ItemFlag.ItemIsEnabled)
            count.setFlags(Qt.ItemFlag.ItemIsEnabled)
            table.setItem(row, 0, item)
            table.setItem(row, 1, count)

        table.resizeColumnsToContents()
        table.horizontalHeader().setMinimumSectionSize(250)
        table.horizontalHeader().setDefaultSectionSize(400)
        table.resizeRowsToContents()
        self.content_layout.addWidget(table)

        canvas = MplCanvas(self, width=6, height=3, dpi=100)
        canvas.axes.clear()
        canvas.axes.bar(items, counts)
        canvas.axes.set_title("Quick Summary - Counts")
        canvas.axes.set_ylabel("Count")
        canvas.axes.tick_params(axis='x', rotation=30)
        canvas.figure.tight_layout()
        canvas.draw()
        canvas.setStyleSheet("border: 1px solid #ccc; padding: 6px;")
        self.content_layout.addWidget(canvas)

        ts = QLabel(f"Chart generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        ts.setStyleSheet("color:#444; padding:4px;")
        ts.setWordWrap(True)
        self.content_layout.addWidget(ts)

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
            b.setFixedHeight(40)
            b.setStyleSheet("padding:10px; font-weight:bold;")
            toolbar_layout.addWidget(b)

        self.content_layout.addLayout(toolbar_layout)

        display_label = QLabel(f"{table_name.capitalize()} List")
        display_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        display_label.setStyleSheet("margin-top: 10px; margin-bottom: 6px;")
        self.content_layout.addWidget(display_label)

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

        if self.current_table == "elections":
            # Enforce 1-year end_date based on start_date or today
            start_date_str = data.get("start_date")
            if start_date_str:
                try:
                    start_date = dt.strptime(start_date_str, "%Y-%m-%d")
                except Exception:
                    start_date = dt.today()
            else:
                start_date = dt.today()
                data["start_date"] = start_date.strftime("%Y-%m-%d")
            data["end_date"] = (start_date + timedelta(days=365)).strftime("%Y-%m-%d")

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
        desc = self.current_desc
        display_cols = [c["Field"] for c in desc if c["Field"].lower() != "password"]
        try:
            pk_idx = display_cols.index(self.pk_column)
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
        if self.current_table == "elections":
            start_date_str = data.get("start_date")
            if start_date_str:
                try:
                    start_date = dt.strptime(start_date_str, "%Y-%m-%d")
                    data["end_date"] = (start_date + timedelta(days=365)).strftime("%Y-%m-%d")
                except Exception:
                    pass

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

        cand_fields = get_table_fields("candidates")
        elect_fields = get_table_fields("elections")
        votes_fields = get_table_fields("votes")

        cand_pk = choose_id_field(cand_fields, prefer="candidates_id") or "id"
        elect_pk = choose_id_field(elect_fields, prefer="elections_id") or "id"
        votes_pk = choose_id_field(votes_fields, prefer="votes_id")

        candidate_fk_in_votes = None
        for f in votes_fields:
            if f.lower() in ("candidate_id", "candidates_id"):
                candidate_fk_in_votes = f
                break
        if not candidate_fk_in_votes:
            for f in votes_fields:
                if f.lower().endswith("_id") and f.lower() not in (votes_pk or "", "voters_id", "users_id"):
                    candidate_fk_in_votes = f
                    break
        if not candidate_fk_in_votes:
            candidate_fk_in_votes = "candidate_id"

        election_fk_in_candidates = None
        for f in cand_fields:
            if f.lower() in ("election_id", "elections_id"):
                election_fk_in_candidates = f
                break
        if not election_fk_in_candidates:
            for f in cand_fields:
                if f.lower().endswith("_id") and f.lower() not in (cand_pk.lower(),):
                    election_fk_in_candidates = f
                    break
        if not election_fk_in_candidates:
            election_fk_in_candidates = "election_id"

        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor(dictionary=True)
            count_expr = f"COUNT(v.`{votes_pk}`)" if votes_pk else "COUNT(*)"

            sql = f"""
                SELECT e.`{elect_pk}` AS election_id, e.title AS election,
                       c.`{cand_pk}` AS candidate_id, c.full_name AS candidate, c.position AS position,
                       {count_expr} AS votes
                FROM candidates c
                LEFT JOIN elections e ON c.`{election_fk_in_candidates}` = e.`{elect_pk}`
                LEFT JOIN votes v ON c.`{cand_pk}` = v.`{candidate_fk_in_votes}`
                GROUP BY c.`{cand_pk}` 
                ORDER BY votes DESC
            """
            cur.execute(sql)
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

        chart_canvas = MplCanvas(self, width=8, height=4, dpi=100)
        chart_canvas.setStyleSheet("border: 1px solid #ccc; padding: 6px;")
        self.content_layout.addWidget(chart_canvas)
        chart_canvas.hide()

        timestamp_label = QLabel()
        timestamp_label.setStyleSheet("color:#444; padding:4px;")
        timestamp_label.setWordWrap(True)
        self.content_layout.addWidget(timestamp_label)
        timestamp_label.hide()

        def show_chart():
            names = [r["candidate"] for r in rows]
            votes = [r["votes"] for r in rows]

            chart_canvas.axes.clear()
            chart_canvas.axes.bar(names, votes)
            chart_canvas.axes.set_title("Votes Per Candidate")
            chart_canvas.axes.set_ylabel("Number of Votes")
            chart_canvas.axes.tick_params(axis='x', rotation=45)
            chart_canvas.figure.tight_layout()
            chart_canvas.draw()

            timestamp_label.setText(f"Chart generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            timestamp_label.show()
            chart_canvas.show()

        btn_chart.clicked.connect(show_chart)

    def detect_field_name(self, desc, prefer=None):
        if not desc:
            return None
        if prefer:
            for c in desc:
                if c["Field"].lower() == prefer.lower():
                    return c["Field"]
        for c in desc:
            if c["Field"].lower().endswith("_id"):
                return c["Field"]
        for c in desc:
            if c["Field"].lower() == "id":
                return c["Field"]
        return None

    def show_reports(self):
        self.clear_content()
        title = QLabel("Reports & Analytics")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        self.content_layout.addWidget(title)

        cand_fields = get_table_fields("candidates")
        votes_fields = get_table_fields("votes")
        elect_fields = get_table_fields("elections")

        cand_pk = choose_id_field(cand_fields, prefer="candidates_id") or "id"
        votes_pk = choose_id_field(votes_fields, prefer="votes_id")
        elect_pk = choose_id_field(elect_fields, prefer="elections_id") or "id"

        candidate_fk_in_votes = None
        for f in votes_fields:
            if f.lower() in ("candidate_id", "candidates_id"):
                candidate_fk_in_votes = f
                break
        if not candidate_fk_in_votes:
            for f in votes_fields:
                if f.lower().endswith("_id") and f.lower() not in (votes_pk or "", "voters_id", "users_id"):
                    candidate_fk_in_votes = f
                    break
        if not candidate_fk_in_votes:
            candidate_fk_in_votes = "candidate_id"

        election_fk_in_candidates = None
        for f in cand_fields:
            if f.lower() in ("election_id", "elections_id"):
                election_fk_in_candidates = f
                break
        if not election_fk_in_candidates:
            for f in cand_fields:
                if f.lower().endswith("_id") and f.lower() not in (cand_pk.lower(),):
                    election_fk_in_candidates = f
                    break
        if not election_fk_in_candidates:
            election_fk_in_candidates = "election_id"

        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor(dictionary=True)
            count_expr = f"COUNT(v.`{votes_pk}`)" if votes_pk else "COUNT(*)"
            sql_cand = f"""
                SELECT c.full_name, {count_expr} AS votes, c.position
                FROM candidates c
                LEFT JOIN votes v ON c.`{cand_pk}` = v.`{candidate_fk_in_votes}`
                GROUP BY c.`{cand_pk}`
                ORDER BY votes DESC
            """
            cur.execute(sql_cand)
            cand = cur.fetchall()

            positions = ['President', 'Vice President', 'Secretary', 'Treasurer']
            winners = {}
            for pos in positions:
                sql_win = f"""
                    SELECT c.full_name, {count_expr} AS votes
                    FROM candidates c
                    LEFT JOIN votes v ON c.`{cand_pk}` = v.`{candidate_fk_in_votes}`
                    WHERE c.position = %s
                    GROUP BY c.`{cand_pk}`
                    ORDER BY votes DESC
                    LIMIT 1
                """
                cur.execute(sql_win, (pos,))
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

        if cand:
            pos_votes = {}
            for row in cand:
                pos_votes[row["position"]] = pos_votes.get(row["position"], 0) + (row["votes"] or 0)
            pos_labels = list(pos_votes.keys())
            pos_counts = list(pos_votes.values())

            canvas_pos = MplCanvas(self, width=8, height=3, dpi=100)
            canvas_pos.setStyleSheet("border: 1px solid #ccc; padding: 6px;")
            canvas_pos.axes.clear()
            canvas_pos.axes.bar(pos_labels, pos_counts)
            canvas_pos.axes.set_title("Total Votes per Position")
            canvas_pos.axes.set_xlabel("Position")
            canvas_pos.axes.set_ylabel("Total Votes")
            canvas_pos.axes.tick_params(axis='x', rotation=45)
            canvas_pos.figure.tight_layout()
            canvas_pos.draw()
            self.content_layout.addWidget(canvas_pos)

            ts1 = QLabel(f"Chart generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            ts1.setStyleSheet("color:#444; padding:4px;")
            ts1.setWordWrap(True)
            self.content_layout.addWidget(ts1)

        self.content_layout.addStretch()

    def logout(self):
        reply = QMessageBox.question(self, " ", "Do you want to Logout?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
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
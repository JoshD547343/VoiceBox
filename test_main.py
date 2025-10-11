# test_main.py
import sys
import mysql.connector
from PyQt6.QtWidgets import QApplication, QMessageBox
from test_login import LoginWindow

# Adjust these to match your MySQL root credentials
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = ""  # put your MySQL root password if any
DB_NAME = "voice_box"

def ensure_database_and_tables():
    """Create database, users table, and a default admin if they don't exist."""
    try:
        # connect without specifying database to create it if needed
        conn = mysql.connector.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASSWORD
        )
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        cursor.execute(f"USE {DB_NAME}")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100),
                username VARCHAR(50) UNIQUE,
                password VARCHAR(100),
                year_level VARCHAR(50),
                role ENUM('admin','user') DEFAULT 'user'
            );
        """)
        # Ensure there's an admin account
        cursor.execute("SELECT * FROM users WHERE username = %s", ("admin",))
        if cursor.fetchone() is None:
            cursor.execute("""
                INSERT INTO users (full_name, username, password, year_level, role)
                VALUES (%s, %s, %s, %s, 'admin')
            """, ("Administrator", "admin", "admin123", "N/A"))
            conn.commit()
        cursor.close()
    except mysql.connector.Error as err:
        print("Database setup error:", err)
        QMessageBox.critical(None, "DB Error", f"Database setup failed: {err}")
        sys.exit(1)
    finally:
        if 'conn' in locals() and conn.is_connected():
            conn.close()

if __name__ == "__main__":
    ensure_database_and_tables()
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())

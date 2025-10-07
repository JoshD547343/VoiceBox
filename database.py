import mysql.connector

DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = ''
DB_NAME = 'voice_box'

def connect_db():
    """Connect to MySQL and ensure the 'voicebox' database exists."""
    try:
        print("🟢 Attempting to connect to database...")
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        conn.commit()
        conn.database = DB_NAME
        print("✅ Database connection established and database selected!")
        return conn
    except mysql.connector.Error as err:
        print(f"❌ Database connection failed: {err}")
        return None

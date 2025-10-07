import mysql.connector

def test_connection():
    try:
        # 🔌 Connect to your MySQL database
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",       # 👈 put your MySQL password here if you have one
            database="voice_box"
        )

        if conn.is_connected():
            print("✅ Successfully connected to MySQL database!")

        # 🧭 Create cursor and execute query
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users")

        users = cursor.fetchall()

        # 🧾 Show all user records
        if users:
            print(f"📋 Found {len(users)} user(s):\n")
            for user in users:
                print(f"ID: {user['id']} | Name: {user['full_name']} | Student ID: {user['username']} | Year: {user['year_level']}")

        else:
            print("⚠️ No users found in the database.")

    except mysql.connector.Error as err:
        print("❌ MySQL Error:", err)
    except Exception as e:
        print("❌ Unexpected Error:", e)
    finally:
        if 'conn' in locals() and conn.is_connected():
            conn.close()
            print("\n🔒 Connection closed.")

if __name__ == "__main__":
    test_connection()

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'family_points.db')

def migrate():
    print(f"Checking database at {DB_PATH}")
    if not os.path.exists(DB_PATH):
        print("Database not found. It will be created on first run.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Check and add columns to child table
    try:
        cursor.execute("SELECT gender FROM child LIMIT 1")
    except sqlite3.OperationalError:
        print("Adding extended columns to child table...")
        cursor.execute("ALTER TABLE child ADD COLUMN gender TEXT")
        cursor.execute("ALTER TABLE child ADD COLUMN age INTEGER")
        cursor.execute("ALTER TABLE child ADD COLUMN grade TEXT")
        cursor.execute("ALTER TABLE child ADD COLUMN avatar TEXT")
        cursor.execute("ALTER TABLE child ADD COLUMN tags TEXT")
        cursor.execute("ALTER TABLE child ADD COLUMN hobbies TEXT")
    
    # Check and add columns to rule table
    try:
        cursor.execute("SELECT category FROM rule LIMIT 1")
    except sqlite3.OperationalError:
        print("Adding category column to rule table...")
        cursor.execute("ALTER TABLE rule ADD COLUMN category TEXT DEFAULT '其他'")

    conn.commit()
    conn.close()
    print("Migration completed.")

if __name__ == '__main__':
    migrate()

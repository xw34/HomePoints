import sqlite3
import os

def add_nickname_column():
    db_path = 'family_points.db'
    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}")
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if column exists
        cursor.execute("PRAGMA table_info(user)")
        columns = [info[1] for info in cursor.fetchall()]
        
        if 'nickname' not in columns:
            print("Adding nickname column to user table...")
            cursor.execute("ALTER TABLE user ADD COLUMN nickname VARCHAR(20)")
            conn.commit()
            print("Column added.")
        else:
            print("nickname column already exists.")
            
        conn.close()
    except Exception as e:
        print(f"Error adding column: {e}")

if __name__ == '__main__':
    add_nickname_column()

import sqlite3
import os

DB_PATH = 'db.sqlite3'

def rebuild_course_table():
    if not os.path.exists(DB_PATH):
        print(f" Database not found at {DB_PATH}")
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        print("Dropping old admissions_course table...")
        cursor.execute("DROP TABLE IF EXISTS admissions_course")
        
        print(" Creating new admissions_course table with all columns...")
        cursor.execute('''
            CREATE TABLE admissions_course (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(200) NOT NULL,
                code VARCHAR(20) NOT NULL UNIQUE,
                duration VARCHAR(50) NOT NULL,
                seats_available INTEGER NOT NULL,
                description TEXT NOT NULL,
                eligibility TEXT NOT NULL,
                fees DECIMAL(10, 2) NOT NULL,
                is_active BOOLEAN NOT NULL DEFAULT 1,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        print("Table recreated successfully!")
        
        # Verify
        cursor.execute("PRAGMA table_info(admissions_course)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f" Table columns: {columns}")
        
    except sqlite3.Error as e:
        print(f"Error: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == '__main__':
    print("Rebuilding admissions_course table...")
    rebuild_course_table()
    print("\n Done! Now run: python manage.py runserver")
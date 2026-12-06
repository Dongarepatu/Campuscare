import sqlite3
import os

# Path to your database
DB_PATH = 'db.sqlite3'

def fix_database():
    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found at {DB_PATH}")
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Check if table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='admissions_course'")
        if not cursor.fetchone():
            print("❌ Table 'admissions_course' does not exist!")
            print("   Run: python manage.py migrate")
            return
        
        # Check current columns
        cursor.execute("PRAGMA table_info(admissions_course)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"📋 Current columns: {columns}")
        
        if 'seats_available' in columns:
            print("✅ Column 'seats_available' already exists!")
        else:
            print("➕ Adding 'seats_available' column...")
            cursor.execute('ALTER TABLE admissions_course ADD COLUMN seats_available INTEGER NOT NULL DEFAULT 50')
            conn.commit()
            print("✅ Column added successfully!")
            
        # Verify
        cursor.execute("PRAGMA table_info(admissions_course)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"📋 Updated columns: {columns}")
        
    except sqlite3.OperationalError as e:
        print(f"❌ Error: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    print("🔧 Fixing database schema...")
    fix_database()
    print("\n✅ Done! Now run: python manage.py runserver")
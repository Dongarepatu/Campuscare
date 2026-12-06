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
        existing_columns = [row[1] for row in cursor.fetchall()]
        print(f"📋 Current columns: {existing_columns}")
        
        # Required columns based on your model
        required_columns = {
            'seats_available': 'INTEGER NOT NULL DEFAULT 50',
            'description': 'TEXT NOT NULL DEFAULT ""',
            'eligibility': 'TEXT NOT NULL DEFAULT ""',
            'fees': 'DECIMAL(10, 2) NOT NULL DEFAULT 0.00',
            'is_active': 'BOOLEAN NOT NULL DEFAULT 1',
            'created_at': 'DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP'
        }
        
        # Add missing columns
        added = []
        for col_name, col_type in required_columns.items():
            if col_name not in existing_columns:
                print(f"➕ Adding '{col_name}' column...")
                cursor.execute(f'ALTER TABLE admissions_course ADD COLUMN {col_name} {col_type}')
                added.append(col_name)
        
        if added:
            conn.commit()
            print(f"✅ Added {len(added)} column(s): {', '.join(added)}")
        else:
            print("✅ All required columns already exist!")
            
        # Verify
        cursor.execute("PRAGMA table_info(admissions_course)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"📋 Final columns: {columns}")
        
    except sqlite3.OperationalError as e:
        print(f"❌ Error: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == '__main__':
    print("🔧 Fixing database schema...")
    fix_database()
    print("\n✅ Done! Now run: python manage.py runserver")
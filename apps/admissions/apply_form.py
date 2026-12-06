import sqlite3
import os

project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_PATH = os.path.join(project_root, 'db.sqlite3')

def fix_admissionform_columns():
    if not os.path.exists(DB_PATH):
        print("Database not found at " + DB_PATH)
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # First check if table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='admissions_admissionform'")
        table_exists = cursor.fetchone()
        
        if not table_exists:
            print("ERROR: Table 'admissions_admissionform' does not exist!")
            print("Creating table now...")
            
            # Create the table
            create_table_sql = """
            CREATE TABLE admissions_admissionform (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                form_number VARCHAR(50),
                receipt_number VARCHAR(50),
                roll_number VARCHAR(50),
                academic_year VARCHAR(20),
                student_name VARCHAR(200) NOT NULL DEFAULT '',
                father_name VARCHAR(200) NOT NULL DEFAULT '',
                mother_name VARCHAR(200) NOT NULL DEFAULT '',
                date_of_birth DATE,
                gender VARCHAR(10) NOT NULL DEFAULT 'male',
                phone VARCHAR(15) NOT NULL DEFAULT '',
                alternate_phone VARCHAR(15),
                email VARCHAR(254) NOT NULL DEFAULT '',
                address TEXT NOT NULL DEFAULT '',
                city VARCHAR(100) NOT NULL DEFAULT '',
                state VARCHAR(100) NOT NULL DEFAULT '',
                pincode VARCHAR(10) NOT NULL DEFAULT '',
                previous_qualification VARCHAR(200) NOT NULL DEFAULT '',
                board_university VARCHAR(200) NOT NULL DEFAULT '',
                passing_year INTEGER NOT NULL DEFAULT 2024,
                marks_obtained DECIMAL(5, 2) NOT NULL DEFAULT 0.00,
                photo VARCHAR(255),
                signature VARCHAR(255),
                documents VARCHAR(255),
                status VARCHAR(20) NOT NULL DEFAULT 'pending',
                remarks TEXT,
                application_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                user_id INTEGER,
                reviewed_by_id INTEGER,
                course_id INTEGER NOT NULL DEFAULT 1
            )
            """
            
            cursor.execute(create_table_sql)
            conn.commit()
            print("Table 'admissions_admissionform' created successfully!")
        
        # Now check columns
        cursor.execute("PRAGMA table_info(admissions_admissionform)")
        existing_columns = [row[1] for row in cursor.fetchall()]
        print("Current columns: " + str(len(existing_columns)))
        print("")
        
        print("Checking form_number column constraints...")
        for row in cursor.execute("PRAGMA table_info(admissions_admissionform)"):
            if row[1] == 'form_number':
                print("   form_number: type=" + str(row[2]) + ", notnull=" + str(row[3]))
        
        columns_to_add = {
            'id': 'INTEGER PRIMARY KEY AUTOINCREMENT',
            'form_number': 'VARCHAR(50) NULL',
            'receipt_number': 'VARCHAR(50) NULL',
            'roll_number': 'VARCHAR(50) NULL',
            'academic_year': 'VARCHAR(20) NULL',
            'student_name': 'VARCHAR(200) NOT NULL DEFAULT ""',
            'father_name': 'VARCHAR(200) NOT NULL DEFAULT ""',
            'mother_name': 'VARCHAR(200) NOT NULL DEFAULT ""',
            'date_of_birth': 'DATE NULL',
            'gender': 'VARCHAR(10) NOT NULL DEFAULT "male"',
            'phone': 'VARCHAR(15) NOT NULL DEFAULT ""',
            'alternate_phone': 'VARCHAR(15) NULL',
            'email': 'VARCHAR(254) NOT NULL DEFAULT ""',
            'address': 'TEXT NOT NULL DEFAULT ""',
            'city': 'VARCHAR(100) NOT NULL DEFAULT ""',
            'state': 'VARCHAR(100) NOT NULL DEFAULT ""',
            'pincode': 'VARCHAR(10) NOT NULL DEFAULT ""',
            'previous_qualification': 'VARCHAR(200) NOT NULL DEFAULT ""',
            'board_university': 'VARCHAR(200) NOT NULL DEFAULT ""',
            'passing_year': 'INTEGER NOT NULL DEFAULT 2024',
            'marks_obtained': 'DECIMAL(5, 2) NOT NULL DEFAULT 0.00',
            'photo': 'VARCHAR(255) NULL',
            'signature': 'VARCHAR(255) NULL',
            'documents': 'VARCHAR(255) NULL',
            'status': 'VARCHAR(20) NOT NULL DEFAULT "pending"',
            'remarks': 'TEXT NULL',
            'application_date': 'DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP',
            'updated_at': 'DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP',
            'user_id': 'INTEGER NULL',
            'reviewed_by_id': 'INTEGER NULL',
            'course_id': 'INTEGER NOT NULL DEFAULT 1'
        }
        
        added = []
        skipped = []
        already_exists = []
        
        for col_name, col_definition in columns_to_add.items():
            if col_name not in existing_columns:
                try:
                    print("Adding column: " + col_name)
                    cursor.execute('ALTER TABLE admissions_admissionform ADD COLUMN ' + col_name + ' ' + col_definition)
                    added.append(col_name)
                except sqlite3.OperationalError as e:
                    print("Could not add " + col_name + ": " + str(e))
                    skipped.append(col_name)
            else:
                already_exists.append(col_name)
        
        print("")
        print("Attempting to fix form_number constraint...")
        try:
            cursor.execute("UPDATE admissions_admissionform SET form_number = 'TEMP' || id WHERE form_number IS NULL OR form_number = ''")
            rows_updated = cursor.rowcount
            if rows_updated > 0:
                print("   Updated " + str(rows_updated) + " rows with temporary form_number")
        except Exception as e:
            print("   Could not update form_number: " + str(e))
        
        if added:
            conn.commit()
            print("")
            print("Successfully added " + str(len(added)) + " columns")
            for col in added:
                print("   " + col)
        
        if already_exists:
            print("")
            print(str(len(already_exists)) + " columns already exist")
        
        if skipped:
            print("")
            print("Skipped " + str(len(skipped)) + " columns")
            for col in skipped:
                print("   " + col)
        
        conn.commit()
        
        cursor.execute("PRAGMA table_info(admissions_admissionform)")
        columns = [row[1] for row in cursor.fetchall()]
        print("")
        print("Total columns now: " + str(len(columns)))
        
        critical_columns = ['id', 'student_name', 'course_id', 'application_date', 'form_number', 'photo', 'signature', 'documents']
        print("")
        print("Critical columns check:")
        for col in critical_columns:
            status = "YES" if col in columns else "NO"
            print("   " + col + ": " + status)
        
    except sqlite3.OperationalError as e:
        print("Error: " + str(e))
        conn.rollback()
    finally:
        conn.close()

if __name__ == '__main__':
    print("=" * 70)
    print("FIXING ADMISSIONS APPLICATION FORM TABLE")
    print("=" * 70)
    print("")
    fix_admissionform_columns()
    print("")
    print("=" * 70)
    print("IMPORTANT: You need to update your forms.py")
    print("to handle the file upload fields properly.")
    print("")
    print("Now restart your server:")
    print("   python manage.py runserver")
    print("=" * 70)
import sqlite3
from config import DATABASE_PATH


class DatabaseManager:
    def __init__(self):
        self.connection = sqlite3.connect(
            DATABASE_PATH,
            check_same_thread=False
        )

        # Enable Foreign Keys
        self.connection.execute("PRAGMA foreign_keys = ON")

        self.cursor = self.connection.cursor()

    # -----------------------------
    # Execute Query
    # -----------------------------
    def execute(self, query, values=()):
        self.cursor.execute(query, values)
        self.connection.commit()

    # -----------------------------
    # Fetch All
    # -----------------------------
    def fetchall(self, query, values=()):
        self.cursor.execute(query, values)
        return self.cursor.fetchall()

    # -----------------------------
    # Fetch One
    # -----------------------------
    def fetchone(self, query, values=()):
        self.cursor.execute(query, values)
        return self.cursor.fetchone()

    # -----------------------------
    # Create Database Tables
    # -----------------------------
    def create_tables(self):

        # -----------------------------
        # Colleges Table
        # -----------------------------
        self.execute("""
        CREATE TABLE IF NOT EXISTS colleges(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            college_name TEXT UNIQUE NOT NULL,

            city TEXT,

            state TEXT,

            email TEXT,

            phone TEXT,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
        """)

        # -----------------------------
        # Messes Table
        # -----------------------------
        self.execute("""
        CREATE TABLE IF NOT EXISTS messes(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            college_id INTEGER NOT NULL,

            mess_name TEXT NOT NULL,

            capacity INTEGER DEFAULT 0,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(college_id)
            REFERENCES colleges(id)

        )
        """)

        # -----------------------------
        # Users Table
        # -----------------------------
        self.execute("""
        CREATE TABLE IF NOT EXISTS users(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            enrollment_no TEXT UNIQUE NOT NULL,

            full_name TEXT NOT NULL,

            email TEXT UNIQUE NOT NULL,

            phone TEXT,

            password_hash TEXT NOT NULL,

            role TEXT NOT NULL,

            department TEXT,

            semester INTEGER,

            section TEXT,

            residence_type TEXT,

            college_id INTEGER,

            mess_id INTEGER,

            photo TEXT NOT NULL,

            must_change_password INTEGER DEFAULT 1,

            failed_attempts INTEGER DEFAULT 0,

            locked_until TIMESTAMP DEFAULT NULL,

            is_active INTEGER DEFAULT 1,

            last_login TIMESTAMP,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(college_id)
                REFERENCES colleges(id),

            FOREIGN KEY(mess_id)
                REFERENCES messes(id)

        )
        """)

        print("✅ Database Tables Created Successfully")

        # -----------------------------
        # Default College
        # -----------------------------
        self.execute("""
        INSERT OR IGNORE INTO colleges
        (id, college_name)
        VALUES
        (1, 'UEM Jaipur')
        """)

        # -----------------------------
        # Default Mess
        # -----------------------------
        self.execute("""
        INSERT OR IGNORE INTO messes
        (id, college_id, mess_name, capacity)
        VALUES
        (1, 1, 'Main Mess', 500)
        """)

        print("✅ Default College & Mess Added Successfully")


# -----------------------------
# Initialize Database
# -----------------------------
db = DatabaseManager()
db.create_tables()
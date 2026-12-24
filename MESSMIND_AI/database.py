
import sqlite3

from config import DATABASE_PATH


class DatabaseManager:

    def __init__(self):
        self.connection = sqlite3.connect(
            DATABASE_PATH,
            check_same_thread=False
        )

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
    # Database Migration
    # -----------------------------
    def migrate_database(self):

        columns = self.fetchall("PRAGMA table_info(users)")
        column_names = [column[1] for column in columns]

        # Employee ID for Manager and Coordinator
        if "employee_id" not in column_names:
            self.execute("""
                ALTER TABLE users
                ADD COLUMN employee_id TEXT
            """)
            print("Employee ID column added successfully")

        # Ensure Employee IDs remain unique
        self.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_users_employee_id
            ON users(employee_id)
        """)

        # Refresh column information
        columns = self.fetchall("PRAGMA table_info(users)")
        column_names = [column[1] for column in columns]

        # Manager ownership for Coordinators
        if "created_by_manager_id" not in column_names:
            self.execute("""
                ALTER TABLE users
                ADD COLUMN created_by_manager_id INTEGER
                REFERENCES users(id)
            """)
            print("Coordinator ownership column added successfully")
        else:
            print("Coordinator ownership column already exists")

        # Index for Manager-wise Coordinator lookup
        self.execute("""
            CREATE INDEX IF NOT EXISTS idx_users_created_by_manager
            ON users(created_by_manager_id)
        """)

        # Refresh column information again
        columns = self.fetchall("PRAGMA table_info(users)")
        column_names = [column[1] for column in columns]

        # Check Enrollment Number is nullable
        enrollment_column = next(
            (
                column for column in columns
                if column[1] == "enrollment_no"
            ),
            None
        )

        if enrollment_column is None:
            raise RuntimeError(
                "Database migration failed: enrollment_no column is missing."
            )

        if enrollment_column[3] == 1:
            raise RuntimeError(
                "Database migration required: enrollment_no "
                "must be nullable. Do not create Manager or Coordinator accounts."
            )

        # Existing password migration
        if "must_change_password" not in column_names:
            self.execute("""
                ALTER TABLE users
                ADD COLUMN must_change_password INTEGER DEFAULT 0
            """)
            print("must_change_password column added successfully")
        else:
            print("must_change_password column already exists")

        print("Database migration checks completed successfully")

    # -----------------------------
    # Create Database Tables
    # -----------------------------
    def create_tables(self):

        # Colleges Table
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

        # Messes Table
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

        # Users Table
        self.execute("""
            CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                enrollment_no TEXT UNIQUE,

                employee_id TEXT UNIQUE,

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

                must_change_password INTEGER DEFAULT 0,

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

        # Login OTP Challenges Table
        self.execute("""
            CREATE TABLE IF NOT EXISTS login_otp_challenges(
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER NOT NULL,

                otp_hash TEXT NOT NULL,

                expires_at TIMESTAMP NOT NULL,

                attempts INTEGER DEFAULT 0,

                resend_count INTEGER DEFAULT 0,

                last_sent_at TIMESTAMP,

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                consumed_at TIMESTAMP,

                FOREIGN KEY(user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        # OTP Index
        self.execute("""
            CREATE INDEX IF NOT EXISTS idx_otp_user_id
            ON login_otp_challenges(user_id)
        """)

        print("Database tables created successfully")

        # Default College
        self.execute("""
            INSERT OR IGNORE INTO colleges
            (id, college_name)
            VALUES (1, 'UEM Jaipur')
        """)

        # Default Mess
        self.execute("""
            INSERT OR IGNORE INTO messes
            (id, college_id, mess_name, capacity)
            VALUES (1, 1, 'Main Mess', 500)
        """)

        print("Default College & Mess added successfully")


# -----------------------------
# Initialize Database
# -----------------------------
db = DatabaseManager()

db.create_tables()
db.migrate_database()

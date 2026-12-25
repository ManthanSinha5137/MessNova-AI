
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

        if "employee_id" not in column_names:
            self.execute("""
                ALTER TABLE users
                ADD COLUMN employee_id TEXT
            """)
            print("Employee ID column added successfully")

        self.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_users_employee_id
            ON users(employee_id)
        """)

        columns = self.fetchall("PRAGMA table_info(users)")
        column_names = [column[1] for column in columns]

        if "created_by_manager_id" not in column_names:
            self.execute("""
                ALTER TABLE users
                ADD COLUMN created_by_manager_id INTEGER
                REFERENCES users(id)
            """)
            print("Coordinator ownership column added successfully")
        else:
            print("Coordinator ownership column already exists")

        self.execute("""
            CREATE INDEX IF NOT EXISTS idx_users_created_by_manager
            ON users(created_by_manager_id)
        """)

        columns = self.fetchall("PRAGMA table_info(users)")
        column_names = [column[1] for column in columns]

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

        # Colleges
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

        # Messes
        self.execute("""
            CREATE TABLE IF NOT EXISTS messes(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                college_id INTEGER NOT NULL,
                mess_name TEXT NOT NULL,
                capacity INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(college_id) REFERENCES colleges(id)
            )
        """)

        # Users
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
                FOREIGN KEY(college_id) REFERENCES colleges(id),
                FOREIGN KEY(mess_id) REFERENCES messes(id)
            )
        """)

        # Login OTP Challenges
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

        self.execute("""
            CREATE INDEX IF NOT EXISTS idx_otp_user_id
            ON login_otp_challenges(user_id)
        """)

        # Weekly Menus
        self.execute("""
            CREATE TABLE IF NOT EXISTS weekly_menus(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                college_id INTEGER NOT NULL,
                mess_id INTEGER NOT NULL,
                menu_date DATE NOT NULL,
                meal_type TEXT NOT NULL
                    CHECK(meal_type IN (
                        'Breakfast', 'Lunch',
                        'Evening Snacks', 'Dinner'
                    )),
                is_published INTEGER DEFAULT 0,
                created_by INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(mess_id, menu_date, meal_type),
                FOREIGN KEY(college_id) REFERENCES colleges(id),
                FOREIGN KEY(mess_id) REFERENCES messes(id),
                FOREIGN KEY(created_by) REFERENCES users(id)
            )
        """)

        # Weekly Menu Items
        self.execute("""
            CREATE TABLE IF NOT EXISTS weekly_menu_items(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                menu_id INTEGER NOT NULL,
                item_name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(menu_id)
                    REFERENCES weekly_menus(id)
                    ON DELETE CASCADE
            )
        """)

        # Food Announcements
        self.execute("""
            CREATE TABLE IF NOT EXISTS food_announcements(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                college_id INTEGER NOT NULL,
                mess_id INTEGER NOT NULL,
                announcement_type TEXT NOT NULL
                    CHECK(announcement_type IN (
                        'New Food Item',
                        'Menu Change',
                        'Special Meal'
                    )),
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                created_by INTEGER NOT NULL,
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(college_id) REFERENCES colleges(id),
                FOREIGN KEY(mess_id) REFERENCES messes(id),
                FOREIGN KEY(created_by) REFERENCES users(id)
            )
        """)

        # Coordinator Activities
        self.execute("""
            CREATE TABLE IF NOT EXISTS coordinator_activities(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                coordinator_id INTEGER NOT NULL,
                college_id INTEGER NOT NULL,
                mess_id INTEGER NOT NULL,
                activity TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(coordinator_id) REFERENCES users(id),
                FOREIGN KEY(college_id) REFERENCES colleges(id),
                FOREIGN KEY(mess_id) REFERENCES messes(id)
            )
        """)

        # Monthly / Weekly PDF Menu Documents
        self.execute("""
            CREATE TABLE IF NOT EXISTS mess_menu_documents(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                college_id INTEGER NOT NULL,
                mess_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                start_date DATE,
                end_date DATE,
                uploaded_by INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'Draft'
                    CHECK(status IN (
                        'Draft', 'Published', 'Archived'
                    )),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                published_at TIMESTAMP,
                FOREIGN KEY(college_id) REFERENCES colleges(id),
                FOREIGN KEY(mess_id) REFERENCES messes(id),
                FOREIGN KEY(uploaded_by) REFERENCES users(id)
            )
        """)

        # Performance Indexes
        self.execute("""
            CREATE INDEX IF NOT EXISTS idx_weekly_menus_mess_date
            ON weekly_menus(mess_id, menu_date)
        """)

        self.execute("""
            CREATE INDEX IF NOT EXISTS idx_announcements_mess
            ON food_announcements(mess_id, created_at)
        """)

        self.execute("""
            CREATE INDEX IF NOT EXISTS idx_coordinator_activities
            ON coordinator_activities(coordinator_id, created_at)
        """)

        self.execute("""
            CREATE INDEX IF NOT EXISTS idx_menu_documents_mess
            ON mess_menu_documents(mess_id, status, created_at)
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

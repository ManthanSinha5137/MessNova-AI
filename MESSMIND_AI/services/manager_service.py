
from pathlib import Path
from datetime import datetime
import secrets
import string

from database import db
from core.security import hash_password
from services.session_service import session


class ManagerService:

    def generate_temporary_password(self):

        uppercase = secrets.choice(string.ascii_uppercase)
        lowercase = secrets.choice(string.ascii_lowercase)
        digit = secrets.choice(string.digits)
        special = secrets.choice("!@#$%^&*()-_+=")

        remaining = "".join(
            secrets.choice(
                string.ascii_letters
                + string.digits
                + "!@#$%^&*()-_+="
            )
            for _ in range(12)
        )

        password = list(
            uppercase + lowercase + digit + special + remaining
        )

        secrets.SystemRandom().shuffle(password)

        return "".join(password)

    def create_manager(self, full_name, email, phone, photo_path):

        # 1. Authorization
        current_user = session.get_session()

        if not current_user or current_user.get("role") != "Super Admin":
            return False, "Only Super Admin can create Manager accounts."

        # 2. Validate input
        if not full_name or not email or not photo_path:
            return False, "Name, email and photo are required."

        full_name = full_name.strip()
        email = email.strip().lower()
        phone = phone.strip()

        if not full_name or not email:
            return False, "Name and email are required."

        # 3. Validate photo file
        photo_file = Path(photo_path)

        if not photo_file.is_file():
            return False, "Manager photo is missing or invalid."

        temporary_password = self.generate_temporary_password()
        password_hash = hash_password(temporary_password)

        current_year = datetime.now().year
        prefix = f"MGR-{current_year}-"

        try:
            # 4. Lock database for safe sequential ID generation
            db.connection.execute("BEGIN IMMEDIATE")

            existing = db.connection.execute(
                "SELECT id FROM users WHERE email = ?",
                (email,)
            ).fetchone()

            if existing:
                db.connection.rollback()
                return False, "Email already exists."

            latest = db.connection.execute(
                """
                SELECT MAX(CAST(
                    SUBSTR(employee_id, ?) AS INTEGER
                ))
                FROM users
                WHERE employee_id LIKE ?
                """,
                (len(prefix) + 1, prefix + "%")
            ).fetchone()

            next_number = (latest[0] or 0) + 1

            employee_id = f"{prefix}{next_number:04d}"

            # 5. Create Manager account
            db.connection.execute(
                """
                INSERT INTO users (
                    enrollment_no,
                    employee_id,
                    full_name,
                    email,
                    phone,
                    password_hash,
                    role,
                    college_id,
                    photo,
                    must_change_password,
                    is_active
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    None,
                    employee_id,
                    full_name,
                    email,
                    phone,
                    password_hash,
                    "Manager",
                    1,
                    str(photo_file.resolve()),
                    1,
                    1
                )
            )

            db.connection.commit()

            return True, {
                "employee_id": employee_id,
                "temporary_password": temporary_password
            }

        except Exception as error:

            db.connection.rollback()

            print("Manager creation error:", error)

            return False, "Unable to create Manager account."


manager_service = ManagerService()

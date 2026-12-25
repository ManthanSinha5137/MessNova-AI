
from pathlib import Path
import secrets
import string

from database import db
from core.security import hash_password
from services.session_service import session


class ManagerService:

    # -----------------------------
    # Generate Temporary Password
    # -----------------------------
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

    # -----------------------------
    # Get Mess-Based ID Prefix
    # -----------------------------
    def get_manager_id_prefix(self, mess_name):

        mess_prefixes = {
            "baba mess": "BAB-MGR-",
            "hygiene mess": "HYG-MGR-",
            "main mess": "MAIN-MGR-"
        }

        return mess_prefixes.get(mess_name.strip().lower())

    # -----------------------------
    # Generate Next Manager ID
    # -----------------------------
    def generate_manager_id(self, prefix):

        latest = db.connection.execute(
            """
            SELECT employee_id
            FROM users
            WHERE employee_id LIKE ?
            """,
            (prefix + "%",)
        ).fetchall()

        numbers = []

        for row in latest:
            employee_id = row[0]

            try:
                number = int(employee_id[len(prefix):])
                numbers.append(number)
            except (TypeError, ValueError):
                continue

        next_number = max(numbers, default=0) + 1

        return f"{prefix}{next_number:03d}"

    # -----------------------------
    # Get Available Messes
    # -----------------------------
    def get_available_messes(self):

        current_user = session.get_session()

        if not current_user or current_user.get("role") != "Super Admin":
            return []

        return db.fetchall(
            """
            SELECT id, mess_name
            FROM messes
            WHERE college_id = 1
            ORDER BY mess_name ASC
            """
        )

    # -----------------------------
    # Create Manager
    # -----------------------------
    def create_manager(
        self,
        full_name,
        email,
        phone,
        photo_path,
        mess_id
    ):

        current_user = session.get_session()

        if not current_user or current_user.get("role") != "Super Admin":
            return False, "Only Super Admin can create Manager accounts."

        if not all([full_name, email, phone, photo_path, mess_id]):
            return False, "All fields including Mess selection are required."

        full_name = full_name.strip()
        email = email.strip().lower()
        phone = phone.strip()

        if not full_name or not email or not phone:
            return False, "Name, email and phone are required."

        try:
            mess_id = int(mess_id)
        except (TypeError, ValueError):
            return False, "Invalid Mess selection."

        photo_file = Path(photo_path)

        if not photo_file.is_file():
            return False, "Manager photo is missing or invalid."

        try:
            db.connection.execute("BEGIN IMMEDIATE")

            mess = db.connection.execute(
                """
                SELECT id, college_id, mess_name
                FROM messes
                WHERE id = ?
                  AND college_id = 1
                """,
                (mess_id,)
            ).fetchone()

            if not mess:
                db.connection.rollback()
                return False, "Selected Mess is invalid."

            college_id = mess[1]
            prefix = self.get_manager_id_prefix(mess[2])

            if not prefix:
                db.connection.rollback()
                return False, "Manager ID prefix is not configured for this Mess."

            existing = db.connection.execute(
                """
                SELECT id
                FROM users
                WHERE email = ?
                """,
                (email,)
            ).fetchone()

            if existing:
                db.connection.rollback()
                return False, "Email already exists."

            employee_id = self.generate_manager_id(prefix)

            temporary_password = self.generate_temporary_password()
            password_hash = hash_password(temporary_password)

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
                    mess_id,
                    photo,
                    must_change_password,
                    is_active
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    None,
                    employee_id,
                    full_name,
                    email,
                    phone,
                    password_hash,
                    "Manager",
                    college_id,
                    mess_id,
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

    # -----------------------------
    # Get All Managers
    # -----------------------------
    def get_all_managers(self):

        current_user = session.get_session()

        if not current_user or current_user.get("role") != "Super Admin":
            return []

        return db.fetchall(
            """
            SELECT
                id,
                employee_id,
                full_name,
                email,
                phone,
                photo,
                is_active,
                created_at
            FROM users
            WHERE role = 'Manager'
            ORDER BY created_at DESC
            """
        )

    # -----------------------------
    # Get Manager's Assigned Mess
    # -----------------------------
    def get_manager_mess_id(self, manager_id):

        current_user = session.get_session()

        if not current_user or current_user.get("role") != "Super Admin":
            return None

        manager = db.fetchone(
            """
            SELECT mess_id
            FROM users
            WHERE id = ?
              AND role = 'Manager'
            """,
            (manager_id,)
        )

        return manager[0] if manager else None

    # -----------------------------
    # Update Manager
    # -----------------------------
    def update_manager(
        self,
        manager_id,
        full_name,
        email,
        phone,
        mess_id
    ):

        current_user = session.get_session()

        if not current_user or current_user.get("role") != "Super Admin":
            return False, "Only Super Admin can update Managers."

        full_name = full_name.strip()
        email = email.strip().lower()
        phone = phone.strip()

        if not full_name or not email:
            return False, "Name and email are required."

        try:
            mess_id = int(mess_id)
        except (TypeError, ValueError):
            return False, "Invalid Mess selection."

        try:
            db.connection.execute("BEGIN IMMEDIATE")

            manager = db.connection.execute(
                """
                SELECT id, college_id, mess_id
                FROM users
                WHERE id = ?
                  AND role = 'Manager'
                """,
                (manager_id,)
            ).fetchone()

            if not manager:
                db.connection.rollback()
                return False, "Manager not found."

            old_mess_id = manager[2]

            mess = db.connection.execute(
                """
                SELECT id, mess_name
                FROM messes
                WHERE id = ?
                  AND college_id = ?
                """,
                (mess_id, manager[1])
            ).fetchone()

            if not mess:
                db.connection.rollback()
                return False, "Selected Mess is invalid."

            existing = db.connection.execute(
                """
                SELECT id
                FROM users
                WHERE email = ?
                  AND id != ?
                """,
                (email, manager_id)
            ).fetchone()

            if existing:
                db.connection.rollback()
                return False, "Email already exists."

            if old_mess_id != mess_id:

                prefix = self.get_manager_id_prefix(mess[1])

                if not prefix:
                    db.connection.rollback()
                    return False, "Manager ID prefix is not configured for this Mess."

                new_employee_id = self.generate_manager_id(prefix)

                db.connection.execute(
                    """
                    UPDATE users
                    SET
                        employee_id = ?,
                        full_name = ?,
                        email = ?,
                        phone = ?,
                        mess_id = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                      AND role = 'Manager'
                    """,
                    (
                        new_employee_id,
                        full_name,
                        email,
                        phone,
                        mess_id,
                        manager_id
                    )
                )

            else:

                db.connection.execute(
                    """
                    UPDATE users
                    SET
                        full_name = ?,
                        email = ?,
                        phone = ?,
                        mess_id = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                      AND role = 'Manager'
                    """,
                    (
                        full_name,
                        email,
                        phone,
                        mess_id,
                        manager_id
                    )
                )

            db.connection.commit()

            return True, "Manager details updated successfully."

        except Exception as error:

            db.connection.rollback()

            print("Manager update error:", error)

            return False, "Unable to update Manager details."

    # -----------------------------
    # Toggle Manager Status
    # -----------------------------
    def toggle_manager_status(self, manager_id, is_active):

        current_user = session.get_session()

        if not current_user or current_user.get("role") != "Super Admin":
            return False, "Only Super Admin can change Manager status."

        try:
            manager = db.fetchone(
                """
                SELECT id
                FROM users
                WHERE id = ?
                  AND role = 'Manager'
                """,
                (manager_id,)
            )

            if not manager:
                return False, "Manager not found."

            db.execute(
                """
                UPDATE users
                SET
                    is_active = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                  AND role = 'Manager'
                """,
                (
                    int(bool(is_active)),
                    manager_id
                )
            )

            return True, (
                "Manager activated successfully."
                if is_active
                else "Manager deactivated successfully."
            )

        except Exception as error:

            print("Manager status error:", error)

            return False, "Unable to update Manager status."

    # -----------------------------
    # Reset Manager Password
    # -----------------------------
    def reset_manager_password(self, manager_id):

        current_user = session.get_session()

        if not current_user or current_user.get("role") != "Super Admin":
            return False, "Only Super Admin can reset Manager passwords."

        try:
            manager = db.fetchone(
                """
                SELECT id, full_name
                FROM users
                WHERE id = ?
                  AND role = 'Manager'
                """,
                (manager_id,)
            )

            if not manager:
                return False, "Manager not found."

            temporary_password = self.generate_temporary_password()
            password_hash = hash_password(temporary_password)

            db.execute(
                """
                UPDATE users
                SET
                    password_hash = ?,
                    must_change_password = 1,
                    failed_attempts = 0,
                    locked_until = NULL,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                  AND role = 'Manager'
                """,
                (
                    password_hash,
                    manager_id
                )
            )

            return True, {
                "manager_name": manager[1],
                "temporary_password": temporary_password
            }

        except Exception as error:

            print("Manager password reset error:", error)

            return False, "Unable to reset Manager password."


manager_service = ManagerService()

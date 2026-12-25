
from pathlib import Path
from datetime import datetime
import secrets
import string

from database import db
from core.security import hash_password
from services.session_service import session


class CoordinatorService:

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
    # Get Available Managers
    # Super Admin Only
    # -----------------------------
    def get_available_managers(self):

        current_user = session.get_session()

        if not current_user or current_user.get("role") != "Super Admin":
            return []

        try:
            managers = db.connection.execute(
                """
                SELECT
                    id,
                    full_name,
                    employee_id,
                    college_id,
                    mess_id
                FROM users
                WHERE role = 'Manager'
                  AND is_active = 1
                  AND college_id IS NOT NULL
                  AND mess_id IS NOT NULL
                ORDER BY full_name
                """
            ).fetchall()

            return [
                {
                    "id": manager[0],
                    "full_name": manager[1],
                    "employee_id": manager[2],
                    "college_id": manager[3],
                    "mess_id": manager[4]
                }
                for manager in managers
            ]

        except Exception as error:
            print("Manager lookup error:", error)
            return []

    # -----------------------------
    # Create Coordinator
    # Manager + Super Admin
    # -----------------------------
    def create_coordinator(
        self,
        full_name,
        email,
        phone,
        photo_path,
        manager_id=None
    ):

        current_user = session.get_session()

        if not current_user:
            return False, "Please login again."

        role = current_user.get("role")

        # Manager creates under own account
        if role == "Manager":

            assigned_manager_id = current_user.get("id")

            if not assigned_manager_id:
                return False, "Invalid Manager session."

        # Super Admin selects a Manager
        elif role == "Super Admin":

            if not manager_id:
                return False, "Please select a Manager."

            assigned_manager_id = manager_id

        else:
            return False, "You are not authorized to create Coordinators."

        # Validate fields
        if not all([full_name, email, phone, photo_path]):
            return False, "All fields are required."

        full_name = full_name.strip()
        email = email.strip().lower()
        phone = phone.strip()

        if not full_name or not email or not phone:
            return False, "All fields are required."

        # Validate photo
        photo_file = Path(photo_path)

        if not photo_file.is_file():
            return False, "Coordinator photo is missing or invalid."

        try:

            # Lock database for safe ID generation
            db.connection.execute("BEGIN IMMEDIATE")

            # Verify selected Manager
            manager = db.connection.execute(
                """
                SELECT id, college_id, mess_id
                FROM users
                WHERE id = ?
                  AND role = 'Manager'
                  AND is_active = 1
                """,
                (assigned_manager_id,)
            ).fetchone()

            if not manager:
                db.connection.rollback()
                return False, "Selected Manager is invalid or inactive."

            manager_college_id = manager[1]
            manager_mess_id = manager[2]

            if not manager_college_id or not manager_mess_id:
                db.connection.rollback()
                return False, "Selected Manager has no assigned College or Mess."

            # Check duplicate email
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

            # Generate Coordinator Employee ID
            current_year = datetime.now().year
            prefix = f"COORD-{current_year}-"

            latest = db.connection.execute(
                """
                SELECT MAX(
                    CAST(SUBSTR(employee_id, ?) AS INTEGER)
                )
                FROM users
                WHERE employee_id LIKE ?
                """,
                (len(prefix) + 1, prefix + "%")
            ).fetchone()

            next_number = (latest[0] or 0) + 1
            employee_id = f"{prefix}{next_number:04d}"

            # Generate temporary password
            temporary_password = self.generate_temporary_password()
            password_hash = hash_password(temporary_password)

            # Create Coordinator account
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
                    is_active,
                    created_by_manager_id
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    None,
                    employee_id,
                    full_name,
                    email,
                    phone,
                    password_hash,
                    "Coordinator",
                    manager_college_id,
                    manager_mess_id,
                    str(photo_file.resolve()),
                    1,
                    1,
                    assigned_manager_id
                )
            )

            db.connection.commit()

            return True, {
                "employee_id": employee_id,
                "temporary_password": temporary_password
            }

        except Exception as error:

            db.connection.rollback()

            print("Coordinator creation error:", error)

            return False, "Unable to create Coordinator account."


    # -----------------------------
    # Check Coordinator Access
    # -----------------------------
    def can_manage_coordinator(self, coordinator_id):

        current_user = session.get_session()

        if not current_user:
            return False

        role = current_user.get("role")

        if role == "Super Admin":
            return True

        if role != "Manager":
            return False

        manager_id = current_user.get("id")

        coordinator = db.connection.execute(
            """
            SELECT id
            FROM users
            WHERE id = ?
              AND role = 'Coordinator'
              AND created_by_manager_id = ?
            """,
            (coordinator_id, manager_id)
        ).fetchone()

        return coordinator is not None

    # -----------------------------
    # Update Coordinator Details
    # -----------------------------
    def update_coordinator(
        self,
        coordinator_id,
        full_name,
        email,
        phone
    ):

        if not self.can_manage_coordinator(coordinator_id):
            return False, "You are not authorized to edit this Coordinator."

        full_name = full_name.strip()
        email = email.strip().lower()
        phone = phone.strip()

        if not full_name or not email or not phone:
            return False, "All fields are required."

        try:
            db.connection.execute("BEGIN IMMEDIATE")

            existing = db.connection.execute(
                """
                SELECT id
                FROM users
                WHERE email = ?
                  AND id != ?
                """,
                (email, coordinator_id)
            ).fetchone()

            if existing:
                db.connection.rollback()
                return False, "Email already exists."

            db.connection.execute(
                """
                UPDATE users
                SET full_name = ?,
                    email = ?,
                    phone = ?
                WHERE id = ?
                  AND role = 'Coordinator'
                """,
                (full_name, email, phone, coordinator_id)
            )

            db.connection.commit()
            return True, "Coordinator details updated successfully."

        except Exception as error:
            db.connection.rollback()
            print("Coordinator update error:", error)
            return False, "Unable to update Coordinator details."

    # -----------------------------
    # Activate / Deactivate
    # -----------------------------
    def toggle_coordinator_status(self, coordinator_id):

        if not self.can_manage_coordinator(coordinator_id):
            return False, "You are not authorized to manage this Coordinator."

        try:
            db.connection.execute("BEGIN IMMEDIATE")

            coordinator = db.connection.execute(
                """
                SELECT is_active
                FROM users
                WHERE id = ?
                  AND role = 'Coordinator'
                """,
                (coordinator_id,)
            ).fetchone()

            if not coordinator:
                db.connection.rollback()
                return False, "Coordinator not found."

            new_status = 0 if coordinator[0] else 1

            db.connection.execute(
                """
                UPDATE users
                SET is_active = ?
                WHERE id = ?
                  AND role = 'Coordinator'
                """,
                (new_status, coordinator_id)
            )

            db.connection.commit()

            message = (
                "Coordinator activated successfully."
                if new_status
                else "Coordinator deactivated successfully."
            )

            return True, message

        except Exception as error:
            db.connection.rollback()
            print("Coordinator status error:", error)
            return False, "Unable to update Coordinator status."

    # -----------------------------
    # Reset Coordinator Password
    # -----------------------------
    def reset_coordinator_password(self, coordinator_id):

        if not self.can_manage_coordinator(coordinator_id):
            return False, "You are not authorized to reset this password."

        try:
            db.connection.execute("BEGIN IMMEDIATE")

            coordinator = db.connection.execute(
                """
                SELECT id
                FROM users
                WHERE id = ?
                  AND role = 'Coordinator'
                """,
                (coordinator_id,)
            ).fetchone()

            if not coordinator:
                db.connection.rollback()
                return False, "Coordinator not found."

            temporary_password = self.generate_temporary_password()
            password_hash = hash_password(temporary_password)

            db.connection.execute(
                """
                UPDATE users
                SET password_hash = ?,
                    must_change_password = 1,
                    failed_attempts = 0,
                    locked_until = NULL
                WHERE id = ?
                  AND role = 'Coordinator'
                """,
                (password_hash, coordinator_id)
            )

            db.connection.commit()

            return True, {
                "temporary_password": temporary_password
            }

        except Exception as error:
            db.connection.rollback()
            print("Coordinator password reset error:", error)
            return False, "Unable to reset Coordinator password."

coordinator_service = CoordinatorService()



from database import db
from core.security import hash_password, verify_password
from datetime import datetime, timedelta
from services.session_service import session
from services.remember_me_service import remember_me
from services.otp_service import otp_service
import secrets
import string


class AuthService:

    # -------------------------
    # Register User
    # -------------------------

    def register_user(
        self,
        full_name,
        email,
        phone,
        password,
        role="Student"
    ):

        existing = db.fetchone(
            "SELECT id FROM users WHERE email=?",
            (email,)
        )

        if existing:
            return False, "Email already exists."

        hashed = hash_password(password)

        db.execute(
            """
            INSERT INTO users
            (
                full_name,
                email,
                phone,
                password_hash,
                role
            )
            VALUES (?,?,?,?,?)
            """,
            (
                full_name,
                email,
                phone,
                hashed,
                role
            )
        )

        return True, "User registered successfully."

    # -------------------------
    # Login - Password + OTP
    # -------------------------

    def login_user(
        self,
        email,
        password,
        remember=False,
        selected_role=None
    ):

        user = db.fetchone(
            """
            SELECT
                id,
                full_name,
                email,
                password_hash,
                role,
                failed_attempts,
                locked_until,
                is_active,
                must_change_password
            FROM users
            WHERE email=?
            """,
            (email,)
        )

        if not user:
            return False, "No account found with this email address."

        (
            user_id,
            name,
            email,
            password_hash,
            role,
            failed_attempts,
            locked_until,
            is_active,
            must_change_password
        ) = user

        if selected_role and role != selected_role:
            return False, (
                f"This account is registered as {role}. "
                f"Please select Login As: {role}."
            )

        if not is_active:
            return False, "Account is disabled."

        if locked_until:

            locked_time = datetime.fromisoformat(locked_until)

            if datetime.now() < locked_time:

                remaining = locked_time - datetime.now()

                minutes = int(
                    remaining.total_seconds() // 60
                ) + 1

                return False, (
                    f"Account locked. Try again in {minutes} minute(s)."
                )

            db.execute(
                """
                UPDATE users
                SET locked_until = NULL,
                    failed_attempts = 0
                WHERE id = ?
                """,
                (user_id,)
            )

            failed_attempts = 0

        if verify_password(password, password_hash):

            db.execute(
                """
                UPDATE users
                SET failed_attempts = 0
                WHERE id = ?
                """,
                (user_id,)
            )

            success, message = otp_service.send_otp(
                user_id,
                email
            )

            if not success:
                return False, message

            user_data = {
                "id": user_id,
                "name": name,
                "email": email,
                "role": role,
                "must_change_password": must_change_password,
                "remember": remember
            }

            # No authenticated session before OTP verification
            return True, user_data

        failed_attempts += 1

        db.execute(
            """
            UPDATE users
            SET failed_attempts = ?
            WHERE id = ?
            """,
            (failed_attempts, user_id)
        )

        if failed_attempts >= 5:

            lock_until = datetime.now() + timedelta(minutes=30)

            db.execute(
                """
                UPDATE users
                SET failed_attempts = 0,
                    locked_until = ?
                WHERE id = ?
                """,
                (
                    lock_until.isoformat(),
                    user_id
                )
            )

            return False, (
                "Too many failed attempts. Account locked for 30 minutes."
            )

        return False, (
            f"Incorrect password. Attempts left: {5 - failed_attempts}"
        )

    # -------------------------
    # Reset Student Password
    # -------------------------

    def reset_student_password(self, student_id):

        student = db.fetchone(
            """
            SELECT id
            FROM users
            WHERE id = ? AND role = 'Student'
            """,
            (student_id,)
        )

        if not student:
            return False, "Student not found."

        characters = (
            string.ascii_letters
            + string.digits
            + "!@#$%"
        )

        temporary_password = (
            secrets.choice(string.ascii_uppercase)
            + secrets.choice(string.ascii_lowercase)
            + secrets.choice(string.digits)
            + secrets.choice("!@#$%")
            + ''.join(
                secrets.choice(characters)
                for _ in range(8)
            )
        )

        hashed_password = hash_password(temporary_password)

        try:
            db.execute(
                """
                UPDATE users
                SET password_hash = ?,
                    must_change_password = 1,
                    failed_attempts = 0,
                    locked_until = NULL,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ? AND role = 'Student'
                """,
                (hashed_password, student_id)
            )

            return True, temporary_password

        except Exception as error:
            print("Password reset error:", error)
            return False, "Unable to reset password."

    # -------------------------
    # Verify Login OTP
    # -------------------------

    def verify_login_otp(self, user_data, entered_otp):

        user_id = user_data["id"]

        success, message = otp_service.verify_otp(
            user_id,
            entered_otp
        )

        if not success:
            return False, message

        # Fetch latest account details after OTP verification
        user = db.fetchone(
            """
            SELECT
                role,
                is_active,
                must_change_password,
                college_id,
                mess_id,
                created_by_manager_id
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        )

        if not user:
            return False, "Account no longer exists."

        (
            current_role,
            is_active,
            must_change_password,
            college_id,
            mess_id,
            created_by_manager_id
        ) = user

        if not is_active:
            return False, "Account is disabled."

        # Validate that the account role has not changed
        if current_role != user_data["role"]:
            return False, (
                "Account role has changed. Please login again."
            )

        # Update latest database values
        user_data["role"] = current_role
        user_data["must_change_password"] = must_change_password
        user_data["college_id"] = college_id
        user_data["mess_id"] = mess_id
        user_data["created_by_manager_id"] = created_by_manager_id

        db.execute(
            """
            UPDATE users
            SET last_login = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (user_id,)
        )

        # Create authenticated session
        session.create_session(user_data)

        if user_data.get("remember"):
            remember_me.save_user(user_data)

        return True, "Login successful."

    # -------------------------
    # Change Password
    # -------------------------

    def change_password(self, user_id, new_password):

        if len(new_password) < 12:
            return False, "Password must contain at least 12 characters."

        if not any(char.isupper() for char in new_password):
            return False, "Password must contain an uppercase letter."

        if not any(char.islower() for char in new_password):
            return False, "Password must contain a lowercase letter."

        if not any(char.isdigit() for char in new_password):
            return False, "Password must contain a number."

        if not any(
            char in "!@#$%^&*()-_+="
            for char in new_password
        ):
            return False, "Password must contain a special character."

        try:
            hashed_password = hash_password(new_password)

            db.execute(
                """
                UPDATE users
                SET password_hash = ?,
                    must_change_password = 0,
                    failed_attempts = 0,
                    locked_until = NULL,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (hashed_password, user_id)
            )

            return True, "Password changed successfully."

        except Exception as error:
            print("Password change error:", error)
            return False, "Unable to change password."

    # -------------------------
    # Check Default Super Admin
    # -------------------------

    def create_default_super_admin(self):

        admin = db.fetchone(
            """
            SELECT id
            FROM users
            WHERE role = ?
            """,
            ("Super Admin",)
        )

        if admin:
            return

        print(
            "No Super Admin account found. "
            "Secure admin setup is required."
        )


auth = AuthService()

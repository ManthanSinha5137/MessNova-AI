from pathlib import Path

from database import db
from core.security import hash_password
from config import ASSET_FOLDER


class StudentService:

    # -----------------------------
    # Add Student
    # -----------------------------
    def add_student(
        self,
        enrollment_no,
        full_name,
        email,
        phone,
        password,
        department,
        semester,
        section,
        residence_type,
        college_id,
        mess_id,
        photo_path
    ):

        existing = db.fetchone(
            "SELECT id FROM users WHERE enrollment_no = ?",
            (enrollment_no,)
        )

        if existing:
            return False, "Enrollment Number already exists."

        existing = db.fetchone(
            "SELECT id FROM users WHERE email = ?",
            (email,)
        )

        if existing:
            return False, "Email already exists."

        password_hash = hash_password(password)

        db.execute(
            """
            INSERT INTO users
            (
                enrollment_no, full_name, email, phone,
                password_hash, role, department, semester,
                section, residence_type, college_id, mess_id, photo,
                must_change_password
            )
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                enrollment_no, full_name, email, phone,
                password_hash, "Student", department, semester,
                section, residence_type, college_id, mess_id,
                photo_path,1
            )
        )

        return True, "Student added successfully."

    # -----------------------------
    # Get All Students
    # -----------------------------
    def get_all_students(self):

        return db.fetchall(
            """
            SELECT
                id, enrollment_no, full_name, department,
                semester, section, residence_type, email,
                phone, photo, is_active
            FROM users
            WHERE role = 'Student'
            ORDER BY enrollment_no
            """
        )

    # -----------------------------
    # Update Student
    # -----------------------------
    def update_student(
        self,
        student_id,
        full_name,
        email,
        phone,
        department,
        semester,
        section,
        residence_type
    ):

        existing = db.fetchone(
            """
            SELECT id FROM users
            WHERE email = ? AND id != ?
            """,
            (email, student_id)
        )

        if existing:
            return False, "Email already belongs to another user."

        try:
            db.execute(
                """
                UPDATE users
                SET
                    full_name = ?,
                    email = ?,
                    phone = ?,
                    department = ?,
                    semester = ?,
                    section = ?,
                    residence_type = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ? AND role = 'Student'
                """,
                (
                    full_name,
                    email,
                    phone,
                    department,
                    semester,
                    section,
                    residence_type,
                    student_id
                )
            )

            return True, "Student details updated successfully."

        except Exception as error:
            print("Student update error:", error)
            return False, "Unable to update student details."


    # -----------------------------
    # Change Student Account Status
    # -----------------------------
    def set_student_status(self, student_id, is_active):

        if is_active not in (0, 1):
            return False, "Invalid account status."

        student = db.fetchone(
            """
            SELECT id FROM users
            WHERE id = ? AND role = 'Student'
            """,
            (student_id,)
        )

        if not student:
            return False, "Student not found."

        try:
            db.execute(
                """
                UPDATE users
                SET is_active = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ? AND role = 'Student'
                """,
                (is_active, student_id)
            )

            return True, "Student account status updated."

        except Exception as error:
            print("Student status error:", error)
            return False, "Unable to update student status."


    # -----------------------------
    # Delete Student
    # -----------------------------
    def delete_student(self, student_id):

        student = db.fetchone(
            """
            SELECT id, full_name, photo
            FROM users
            WHERE id = ? AND role = 'Student'
            """,
            (student_id,)
        )

        if not student:
            return False, "Student not found."

        student_id, full_name, photo_path = student

        try:
            # Step 1: Delete student using a database transaction.
            db.connection.execute("BEGIN")

            cursor = db.connection.execute(
                """
                DELETE FROM users
                WHERE id = ? AND role = 'Student'
                """,
                (student_id,)
            )

            if cursor.rowcount != 1:
                db.connection.rollback()
                return False, "Student could not be deleted."

            db.connection.commit()

        except Exception as error:
            db.connection.rollback()
            print("Student deletion error:", error)
            return False, "Unable to delete student."

        # Step 2: Safely clean up the student's photo.
        try:
            if photo_path:

                photo_folder = (
                    Path(ASSET_FOLDER) / "uploads" / "students"
                ).resolve()

                photo_file = Path(photo_path).resolve()

                # Never delete files outside the student photo folder.
                if photo_file.is_relative_to(photo_folder):

                    # Preserve the photo if another record uses it.
                    remaining = db.fetchone(
                        """
                        SELECT COUNT(*)
                        FROM users
                        WHERE photo = ?
                        """,
                        (photo_path,)
                    )[0]

                    if remaining == 0 and photo_file.is_file():
                        photo_file.unlink()

        except Exception as error:
            print("Student photo cleanup warning:", error)

            return True, (
                "Student deleted successfully, but photo cleanup failed."
            )

        return True, "Student deleted successfully."
    
student_service = StudentService()

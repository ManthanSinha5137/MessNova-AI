
from email import message
import re
import uuid
from pathlib import Path
from io import BytesIO

import streamlit as st
from PIL import Image

from config import ASSET_FOLDER
from services.student_service import student_service


MAX_PHOTO_SIZE = 5 * 1024 * 1024  # 5 MB


def validate_student_form(
    photo,
    enrollment_no,
    full_name,
    email,
    phone,
    password,
    section
):
    """Validate all required student registration fields."""

    if photo is None:
        return False, "Student photo is required."

    if photo.size > MAX_PHOTO_SIZE:
        return False, "Photo size must not exceed 5 MB."

    if not enrollment_no.strip():
        return False, "Enrollment Number is required."

    if not full_name.strip():
        return False, "Full Name is required."

    if not re.fullmatch(r"[A-Za-z .'-]{2,100}", full_name.strip()):
        return False, "Please enter a valid full name."

    if not email.strip():
        return False, "Email is required."

    email_pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    if not re.fullmatch(email_pattern, email.strip()):
        return False, "Please enter a valid email address."

    if not phone.strip():
        return False, "Phone Number is required."

    phone_digits = re.sub(r"\D", "", phone)

    if phone_digits.startswith("91") and len(phone_digits) == 12:
        phone_digits = phone_digits[2:]

    if len(phone_digits) != 10 or phone_digits[0] not in "6789":
        return False, "Enter a valid 10-digit Indian mobile number."

    if not password:
        return False, "Password is required."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    if not section.strip():
        return False, "Section is required."

    # Verify that the uploaded file is a genuine JPG or PNG image.
    try:
        image = Image.open(BytesIO(photo.getvalue()))

        if image.format not in ("JPEG", "PNG"):
            return False, "Only JPG and PNG images are allowed."

        image.verify()

    except Exception:
        return False, "Uploaded file is not a valid image."

    return True, "Validation successful."


def show_student_form():

    st.subheader("👨‍🎓 Add New Student")

    with st.form("student_form", clear_on_submit=False):

        photo = st.file_uploader(
            "📷 Upload Student Photo *",
            type=["jpg", "jpeg", "png"],
            help="Maximum file size: 5 MB"
        )

        st.caption("Maximum 5 MB per file • JPG, JPEG, PNG")

        col1, col2 = st.columns(2)

        with col1:

            enrollment_no = st.text_input(
                "🎓 Enrollment Number *"
            )

            full_name = st.text_input(
                "👤 Full Name *"
            )

            email = st.text_input(
                "📧 Email *"
            )

            phone = st.text_input(
                "📱 Phone Number *",
                placeholder="9876543210"
            )

            password = st.text_input(
                "🔒 Password *",
                type="password",
                help="Minimum 8 characters"
            )

        with col2:

            department = st.selectbox(
                "🏫 Department *",
                [
                    "Computer Science",
                    "Artificial Intelligence",
                    "Electronics",
                    "Mechanical",
                    "Civil",
                    "Electrical",
                    "Management",
                    "Other"
                ]
            )

            semester = st.selectbox(
                "🎓 Semester *",
                [1, 2, 3, 4, 5, 6, 7, 8]
            )

            section = st.text_input(
                "🅰️ Section *"
            )

            residence_type = st.selectbox(
                "🏠 Residence Type",
                ["Hosteller", "Day Scholar"]
            )

            college_id = st.number_input(
                "🏫 College ID",
                min_value=1,
                value=1,
                step=1
            )

            mess_id = st.number_input(
                "🍽️ Mess ID",
                min_value=1,
                value=1,
                step=1
            )

        submitted = st.form_submit_button(
            "💾 Create Student",
            use_container_width=True
        )

        if submitted:

            # Step 1: Validate form data.
            is_valid, message = validate_student_form(
                photo,
                enrollment_no,
                full_name,
                email,
                phone,
                password,
                section
            )

            if not is_valid:
                st.error(message)
                return

            enrollment_no = enrollment_no.strip()
            full_name = full_name.strip()
            email = email.strip().lower()
            section = section.strip()

            phone_digits = re.sub(r"\D", "", phone)

            if phone_digits.startswith("91") and len(phone_digits) == 12:
                phone_digits = phone_digits[2:]

            # Step 2: Prepare a unique photo filename.
            extension = "jpg" if photo.type == "image/jpeg" else "png"

            upload_folder = (
                Path(ASSET_FOLDER) / "uploads" / "students"
            )

            upload_folder.mkdir(parents=True, exist_ok=True)

            filename = f"{uuid.uuid4().hex}.{extension}"
            photo_path = upload_folder / filename

            try:

                # Step 3: Save the validated photo.
                photo_path.write_bytes(photo.getvalue())

                # Step 4: Save student details in database.
                success, message = student_service.add_student(
                    enrollment_no=enrollment_no,
                    full_name=full_name,
                    email=email,
                    phone=phone_digits,
                    password=password,
                    department=department,
                    semester=semester,
                    section=section,
                    residence_type=residence_type,
                    college_id=int(college_id),
                    mess_id=int(mess_id),
                    photo_path=str(photo_path)
                )

                if success:
                    st.session_state["student_created_message"] = (
                        "Student is created successfully! 🎉"
                    )
                    st.session_state["show_student_form"] = False
                    st.rerun()
                else:
                    # Remove photo if database registration fails.
                    photo_path.unlink(missing_ok=True)
                    st.error(message)

            except Exception as error:

                # Avoid keeping an unused photo after an error.
                photo_path.unlink(missing_ok=True)

                st.error(
                    "Student registration failed. "
                    "Please check the details and try again."
                )

                print("Student registration error:", error)

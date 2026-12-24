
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

    try:
        image = Image.open(BytesIO(photo.getvalue()))

        if image.format not in ("JPEG", "PNG"):
            return False, "Only JPG and PNG images are allowed."

        image.verify()

    except Exception:
        return False, "Uploaded file is not a valid image."

    return True, "Validation successful."


def show_student_form():

    # Premium Student Form Styling
    st.markdown("""
    <style>

    /* Main form background */
    div[data-testid="stForm"] {
        background: #FFFFFF !important;
        padding: 30px !important;
        border: 1px solid #F0E5DC !important;
        border-radius: 20px !important;
        box-shadow: 0 8px 30px rgba(0,0,0,0.07) !important;
    }

    /* Form headings */
    div[data-testid="stForm"] h3 {
        color: #D96820 !important;
        font-weight: 750 !important;
    }

    /* Labels */
    div[data-testid="stForm"] label {
        color: #343434 !important;
        font-weight: 600 !important;
    }

    /* Input fields */
    div[data-testid="stForm"] input,
    div[data-testid="stForm"] div[data-baseweb="select"] > div {
        background: #FFFCFA !important;
        border-radius: 9px !important;
        border-color: #E8D9CD !important;
    }

    /* Input focus */
    div[data-testid="stForm"] input:focus {
        border-color: #E87524 !important;
        box-shadow: 0 0 0 1px #E87524 !important;
    }

    /* File uploader */
    div[data-testid="stForm"] section[data-testid="stFileUploaderDropzone"] {
        background: #FFF7F0 !important;
        border: 1px dashed #E87524 !important;
        border-radius: 12px !important;
    }

    /* Submit button */
    div[data-testid="stForm"] button[kind="primaryFormSubmit"] {
        background: linear-gradient(135deg, #F28A35, #D85D19) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        padding: 12px !important;
        transition: all 0.2s ease;
    }

    div[data-testid="stForm"] button[kind="primaryFormSubmit"]:hover {
        background: #C95116 !important;
        box-shadow: 0 5px 15px rgba(216,93,25,0.25) !important;
    }

    </style>
    """, unsafe_allow_html=True)

    # Form Header
    st.markdown("""
    <div style="
        background: linear-gradient(120deg, #FFF1E5, #FFFFFF);
        padding: 22px 25px;
        border-radius: 15px;
        border-left: 5px solid #E87524;
        margin-bottom: 22px;
    ">
        <h2 style="color:#C65B19; margin:0; font-size:26px;">
            👨‍🎓 Add New Student
        </h2>
        <p style="color:#76533E; margin:7px 0 0 0; font-size:14px;">
            Register a new student in your MessNova AI management system.
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("student_form", clear_on_submit=False):

        st.markdown("### 📋 Personal Information")

        photo = st.file_uploader(
            "📷 Upload Student Photo *",
            type=["jpg", "jpeg", "png"],
            help="Maximum file size: 5 MB"
        )

        st.caption("Maximum 5 MB per file • JPG, JPEG, PNG")

        col1, col2 = st.columns(2)

        with col1:

            enrollment_no = st.text_input(
                "🎓 Enrollment Number *",
                placeholder="Enter enrollment number"
            )

            full_name = st.text_input(
                "👤 Full Name *",
                placeholder="Enter student's full name"
            )

            email = st.text_input(
                "📧 Email Address *",
                placeholder="student@example.com"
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
                "🅰️ Section *",
                placeholder="Enter section"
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

        st.markdown("---")

        submitted = st.form_submit_button(
            "💾 Create Student",
            use_container_width=True,
            type="primary"
        )

        if submitted:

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

            extension = "jpg" if photo.type == "image/jpeg" else "png"

            upload_folder = (
                Path(ASSET_FOLDER) / "uploads" / "students"
            )

            upload_folder.mkdir(parents=True, exist_ok=True)

            filename = f"{uuid.uuid4().hex}.{extension}"
            photo_path = upload_folder / filename

            try:

                photo_path.write_bytes(photo.getvalue())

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

                    photo_path.unlink(missing_ok=True)
                    st.error(message)

            except Exception as error:

                photo_path.unlink(missing_ok=True)

                st.error(
                    "Student registration failed. "
                    "Please check the details and try again."
                )

                print("Student registration error:", error)

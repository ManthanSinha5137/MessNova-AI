
import re
import uuid
from pathlib import Path
from io import BytesIO

import streamlit as st
from PIL import Image

from config import ASSET_FOLDER
from services.manager_service import manager_service


MAX_PHOTO_SIZE = 5 * 1024 * 1024


def validate_manager_form(photo, full_name, email, phone):

    if photo is None:
        return False, "Manager photo is required."

    if photo.size > MAX_PHOTO_SIZE:
        return False, "Photo size must not exceed 5 MB."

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

    try:
        image = Image.open(BytesIO(photo.getvalue()))

        if image.format not in ("JPEG", "PNG"):
            return False, "Only JPG and PNG images are allowed."

        image.verify()

    except Exception:
        return False, "Uploaded file is not a valid image."

    return True, "Validation successful."


def show_manager_form():

    st.subheader("👨‍💼 Add New Manager")

    with st.form("manager_form", clear_on_submit=False):

        photo = st.file_uploader(
            "📷 Upload Manager Photo *",
            type=["jpg", "jpeg", "png"],
            help="Maximum file size: 5 MB"
        )

        st.caption("Maximum 5 MB per file • JPG, JPEG, PNG")

        full_name = st.text_input("👤 Full Name *")

        email = st.text_input("📧 Email *")

        phone = st.text_input(
            "📱 Phone Number *",
            placeholder="9876543210"
        )

        submitted = st.form_submit_button(
            "💾 Create Manager",
            use_container_width=True
        )

        if submitted:

            is_valid, message = validate_manager_form(
                photo,
                full_name,
                email,
                phone
            )

            if not is_valid:
                st.error(message)
                return

            full_name = full_name.strip()
            email = email.strip().lower()

            phone_digits = re.sub(r"\D", "", phone)

            if phone_digits.startswith("91") and len(phone_digits) == 12:
                phone_digits = phone_digits[2:]

            upload_folder = (
                Path(ASSET_FOLDER) / "uploads" / "managers"
            )

            upload_folder.mkdir(parents=True, exist_ok=True)

            extension = "jpg" if photo.type == "image/jpeg" else "png"

            filename = f"{uuid.uuid4().hex}.{extension}"
            photo_path = upload_folder / filename

            try:

                photo_path.write_bytes(photo.getvalue())

                success, result = manager_service.create_manager(
                    full_name=full_name,
                    email=email,
                    phone=phone_digits,
                    photo_path=str(photo_path)
                )

                if success:

                    st.session_state["manager_created_message"] = {
                        "employee_id": result["employee_id"],
                        "temporary_password": result["temporary_password"]
                    }

                    st.session_state["show_manager_form"] = False
                    st.rerun()

                else:

                    photo_path.unlink(missing_ok=True)
                    st.error(result)

            except Exception as error:

                photo_path.unlink(missing_ok=True)

                st.error(
                    "Manager registration failed. "
                    "Please check the details and try again."
                )

                print("Manager registration error:", error)

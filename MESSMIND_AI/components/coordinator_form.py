
import re
import uuid
from pathlib import Path
from io import BytesIO

import streamlit as st
from PIL import Image

from config import ASSET_FOLDER
from services.coordinator_service import coordinator_service
from services.session_service import session


MAX_PHOTO_SIZE = 5 * 1024 * 1024


# -----------------------------
# Validate Coordinator Form
# -----------------------------
def validate_coordinator_form(photo, full_name, email, phone):

    if photo is None:
        return False, "Coordinator photo is required."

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


# -----------------------------
# Get Manager Lookup
# -----------------------------
def get_manager_lookup():

    managers = coordinator_service.get_available_managers()
    manager_lookup = {}

    for manager in managers:

        manager_id = manager["id"]
        full_name = manager["full_name"]
        employee_id = manager.get("employee_id") or "N/A"

        manager_lookup[manager_id] = (
            f"{full_name} ({employee_id})"
        )

    return manager_lookup


# -----------------------------
# Premium Coordinator Form
# -----------------------------
def show_coordinator_form():

    current_user = session.get_session()

    if not current_user:
        st.error("Please login again.")
        return

    role = current_user.get("role")

    if role not in ("Manager", "Super Admin"):
        st.error("You are not authorized to create Coordinators.")
        return

    manager_lookup = {}

    if role == "Super Admin":

        manager_lookup = get_manager_lookup()

        if not manager_lookup:
            st.error(
                "No active Managers with assigned Mess are available. "
                "Please create or assign a Manager first."
            )
            return

    # Premium Form Styling
    st.markdown("""
    <style>

    div[data-testid="stForm"] {
        background: #FFFFFF !important;
        padding: 30px !important;
        border: 1px solid #F0E5DC !important;
        border-radius: 20px !important;
        box-shadow: 0 8px 30px rgba(0,0,0,0.07) !important;
    }

    div[data-testid="stForm"] h3 {
        color: #D96820 !important;
        font-weight: 750 !important;
    }

    div[data-testid="stForm"] label {
        color: #343434 !important;
        font-weight: 600 !important;
    }

    div[data-testid="stForm"] input,
    div[data-testid="stForm"] div[data-baseweb="select"] > div {
        background: #FFFCFA !important;
        border-radius: 9px !important;
        border-color: #E8D9CD !important;
    }

    div[data-testid="stForm"] input:focus {
        border-color: #E87524 !important;
        box-shadow: 0 0 0 1px #E87524 !important;
    }

    div[data-testid="stForm"] section[data-testid="stFileUploaderDropzone"] {
        background: #FFF7F0 !important;
        border: 1px dashed #E87524 !important;
        border-radius: 12px !important;
    }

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
            👨‍💼 Add New Coordinator
        </h2>
        <p style="color:#76533E; margin:7px 0 0 0; font-size:14px;">
            Register a Coordinator in your MessNova AI management system.
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("coordinator_form", clear_on_submit=False):

        st.markdown("### 📋 Coordinator Information")

        photo = st.file_uploader(
            "📷 Upload Coordinator Photo *",
            type=["jpg", "jpeg", "png"],
            help="Maximum file size: 5 MB"
        )

        st.caption("Maximum 5 MB per file • JPG, JPEG, PNG")

        col1, col2 = st.columns(2)

        with col1:

            full_name = st.text_input(
                "👤 Full Name *",
                placeholder="Enter coordinator's full name"
            )

            email = st.text_input(
                "📧 Email Address *",
                placeholder="coordinator@example.com"
            )

        with col2:

            phone = st.text_input(
                "📱 Phone Number *",
                placeholder="9876543210"
            )

            selected_manager_id = None

            if role == "Super Admin":

                selected_manager_id = st.selectbox(
                    "👨‍💼 Assign Under Manager *",
                    options=list(manager_lookup.keys()),
                    format_func=lambda manager_id: manager_lookup[manager_id]
                )

            else:

                st.text_input(
                    "🏢 Assigned Mess",
                    value="Automatically inherited from your Manager account",
                    disabled=True
                )

        st.markdown("---")

        submitted = st.form_submit_button(
            "💾 Create Coordinator",
            use_container_width=True,
            type="primary"
        )

        if submitted:

            is_valid, message = validate_coordinator_form(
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
                Path(ASSET_FOLDER) / "uploads" / "coordinators"
            )

            upload_folder.mkdir(parents=True, exist_ok=True)

            extension = "jpg" if photo.type == "image/jpeg" else "png"

            filename = f"{uuid.uuid4().hex}.{extension}"
            photo_path = upload_folder / filename

            try:

                photo_path.write_bytes(photo.getvalue())

                success, result = coordinator_service.create_coordinator(
                    full_name=full_name,
                    email=email,
                    phone=phone_digits,
                    photo_path=str(photo_path),
                    manager_id=selected_manager_id
                )

                if success:

                    st.session_state["coordinator_created_message"] = {
                        "employee_id": result["employee_id"],
                        "temporary_password": result["temporary_password"]
                    }

                    st.session_state["show_coordinator_form"] = False

                    st.rerun()

                else:

                    photo_path.unlink(missing_ok=True)
                    st.error(result)

            except Exception as error:

                photo_path.unlink(missing_ok=True)

                st.error(
                    "Coordinator registration failed. "
                    "Please check the details and try again."
                )

                print("Coordinator registration error:", error)

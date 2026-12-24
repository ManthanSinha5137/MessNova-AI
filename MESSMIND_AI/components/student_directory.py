
import streamlit as st

from pathlib import Path
from database import db
from services.student_service import student_service
from services.auth_service import auth


def show_student_directory():

    # ==========================================
    # STUDENT DIRECTORY THEME
    # ==========================================

    st.markdown("""
    <style>

    /* Main white directory container */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF !important;
        border: 1px solid #F0E1D5 !important;
        border-radius: 20px !important;
        padding: 22px !important;
        box-shadow: 0 8px 28px rgba(0,0,0,0.07) !important;
    }

    /* ALL DIRECTORY HEADINGS - ORANGE */
    div[data-testid="stMarkdownContainer"] h2,
    div[data-testid="stMarkdownContainer"] h3,
    div[data-testid="stExpander"] h3 {
        color: #F39A55 !important;
        font-weight: 800 !important;
    }

    /* SEARCH STUDENT, DEPARTMENT, SEMESTER - ORANGE */
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label,
    .stTextInput label,
    .stSelectbox label {
        color: #F39A55 !important;
        font-weight: 800 !important;
    }

    /* Dropdown */
    div[data-testid="stVerticalBlockBorderWrapper"] div[data-baseweb="select"] > div {
        background: #FFFCFA !important;
        border-color: #E5D4C7 !important;
        color: #292929 !important;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] div[data-baseweb="select"] span {
        color: #292929 !important;
    }

    /* Expander cards */
    div[data-testid="stExpander"] {
        background: #FFFFFF !important;
        border: 1px solid #EAD9CB !important;
        border-radius: 13px !important;
        margin-bottom: 12px !important;
        overflow: hidden !important;
    }

    div[data-testid="stExpander"] summary {
        background: #FFF7F0 !important;
        border-radius: 12px !important;
    }

    div[data-testid="stExpander"] summary p,
    div[data-testid="stExpander"] summary span {
        color: #A94712 !important;
        font-weight: 700 !important;
    }

    div[data-testid="stExpander"] summary:hover {
        background: #FFEBDD !important;
    }

    /* Student count */
    .student-count {
        background: #FFF2E7;
        border-left: 5px solid #E87524;
        border-radius: 9px;
        padding: 13px 16px;
        margin: 15px 0 20px 0;
        color: #58351F !important;
        font-size: 14px;
        font-weight: 650;
    }

    .student-count strong {
        color: #C65316 !important;
        font-size: 16px;
    }

    /* Section separators */
    div[data-testid="stExpander"] hr {
        border-color: #EADFD7 !important;
    }

    /* Buttons */
    div[data-testid="stVerticalBlockBorderWrapper"] button {
        border-radius: 9px !important;
        font-weight: 650 !important;
        transition: all 0.2s ease !important;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] button[kind="primary"] {
        background: linear-gradient(135deg, #F28A35, #D85D19) !important;
        color: #FFFFFF !important;
        border: none !important;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] button[kind="secondary"] {
        background: #FFF2E7 !important;
        color: #B94D13 !important;
        border: 1px solid #E7B58F !important;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] button:hover {
        border-color: #D96820 !important;
    }

    /* Student photos */
    div[data-testid="stExpander"] img {
        border-radius: 12px !important;
        border: 2px solid #F1D7C3 !important;
    }

   /* STUDENT SEARCH AND FILTER LABELS - LIGHT GREY */

    div[data-testid="stTextInput"] [data-testid="stWidgetLabel"],
    div[data-testid="stTextInput"] [data-testid="stWidgetLabel"] p,
    div[data-testid="stTextInput"] [data-testid="stWidgetLabel"] label,
    div[data-testid="stSelectbox"] [data-testid="stWidgetLabel"],
    div[data-testid="stSelectbox"] [data-testid="stWidgetLabel"] p,
    div[data-testid="stSelectbox"] [data-testid="stWidgetLabel"] label {
        color: #C1D2CE !important;
        -webkit-text-fill-color: #C1D2CE !important;
        font-weight: 700 !important;
    }

/* SEARCH INPUT PLACEHOLDER */
    div[data-testid="stTextInput"] input::placeholder {
        color: #C1D2CE !important;
        -webkit-text-fill-color: #C1D2CE !important;
        opacity: 1 !important;
}

    </style>
    """, unsafe_allow_html=True)

    # ==========================================
    # MAIN DIRECTORY WHITE CARD
    # ==========================================

    with st.container(border=True):

        st.markdown("""
        <div style="
            background:linear-gradient(120deg,#FFF0E3,#FFFFFF);
            padding:20px 23px;
            border-radius:14px;
            border-left:5px solid #E87524;
            margin-bottom:20px;
        ">
            <h2 style="
                color:#F39A55 !important;
                margin:0;
                font-size:26px;
            ">
                🎓 Student Directory
            </h2>
            <p style="
                color:#74523B !important;
                margin:7px 0 0 0;
                font-size:14px;
            ">
                Search, view and manage registered students.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if "student_deleted_message" in st.session_state:
            st.success(st.session_state.pop("student_deleted_message"))

        students = db.fetchall("""
            SELECT
                id,
                enrollment_no,
                full_name,
                email,
                phone,
                department,
                semester,
                section,
                residence_type,
                photo,
                is_active
            FROM users
            WHERE role = 'Student'
            ORDER BY created_at DESC
        """)

        if not students:
            st.info("No students registered yet.")
            return

        # ======================================
        # SEARCH AND FILTERS
        # ======================================

        st.markdown("### 🔍 Search & Filter Students")

        search = st.text_input(
            "Search Student",
            placeholder="Enter name or enrollment number",
            key="student_search"
        )

        col1, col2 = st.columns(2)

        departments = sorted(set(
            row[5] for row in students if row[5]
        ))

        semesters = sorted(set(
            row[6] for row in students if row[6] is not None
        ))

        with col1:
            selected_department = st.selectbox(
                "🏫 Department",
                ["All"] + departments,
                key="student_department_filter"
            )

        with col2:
            selected_semester = st.selectbox(
                "🎓 Semester",
                ["All"] + semesters,
                key="student_semester_filter"
            )

        # ======================================
        # APPLY FILTERS
        # ======================================

        filtered_students = []

        for student in students:

            enrollment = student[1] or ""
            name = student[2] or ""

            if search.lower() not in (
                name.lower() + " " + enrollment.lower()
            ):
                continue

            if (
                selected_department != "All"
                and student[5] != selected_department
            ):
                continue

            if (
                selected_semester != "All"
                and student[6] != selected_semester
            ):
                continue

            filtered_students.append(student)

        st.markdown("---")

        st.markdown(
            f"""
            <div class="student-count">
                👥 Showing <strong>{len(filtered_students)}</strong>
                of <strong>{len(students)}</strong> registered students
            </div>
            """,
            unsafe_allow_html=True
        )

        if not filtered_students:
            st.warning("No matching students found.")
            return

        # ======================================
        # STUDENT DIRECTORY LIST
        # ======================================

        st.markdown("### 👥 Registered Students")

        for student in filtered_students:

            (
                student_id,
                enrollment,
                name,
                email,
                phone,
                department,
                semester,
                section,
                residence,
                photo_path,
                is_active
            ) = student

            with st.expander(
                f"👤 {name}  |  {enrollment}",
                expanded=False
            ):

                # STUDENT PROFILE
                st.markdown("### 👤 Student Profile")

                col1, col2 = st.columns([1, 2])

                with col1:

                    if photo_path and Path(photo_path).is_file():

                        try:
                            st.image(
                                photo_path,
                                caption=name,
                                width=180
                            )

                        except Exception as error:

                            print(
                                f"Invalid student photo for ID {student_id}: {error}"
                            )

                            st.warning(
                                "Student photo is invalid or cannot be displayed."
                            )

                    else:
                        st.info("Student photo not available.")

                with col2:

                    st.markdown(f"**Full Name:** {name}")
                    st.markdown(f"**Student ID:** {student_id}")
                    st.markdown(f"**Enrollment:** {enrollment}")
                    st.markdown(f"**Email:** {email or 'N/A'}")
                    st.markdown(f"**Phone:** {phone or 'N/A'}")
                    st.markdown(f"**Department:** {department or 'N/A'}")
                    st.markdown(f"**Semester:** {semester or 'N/A'}")
                    st.markdown(f"**Section:** {section or 'N/A'}")
                    st.markdown(f"**Residence:** {residence or 'N/A'}")

                    if is_active:
                        st.success("● Active Student")
                    else:
                        st.warning("● Inactive Student")

                # PASSWORD MANAGEMENT
                st.divider()

                st.markdown("### 🔐 Password Management")

                if st.button(
                    "🔄 Reset Student Password",
                    key=f"reset_password_{student_id}",
                    type="secondary"
                ):

                    success, result = auth.reset_student_password(student_id)

                    if success:
                        st.session_state[
                            f"temp_password_{student_id}"
                        ] = result
                    else:
                        st.error(result)

                temporary_password = st.session_state.get(
                    f"temp_password_{student_id}"
                )

                if temporary_password:

                    st.success("Password reset successfully!")
                    st.code(temporary_password)

                    if st.button(
                        "📋 Copy Temporary Password",
                        key=f"copy_password_{student_id}"
                    ):
                        st.code(temporary_password)
                        st.info("Select and copy the password above.")

                # ACCOUNT STATUS
                st.divider()

                st.markdown("### ⚙️ Account Status")

                if is_active:

                    st.success("Student Account: Active")

                    if st.button(
                        "🔒 Deactivate Student",
                        key=f"deactivate_{student_id}",
                        type="secondary"
                    ):

                        success, message = student_service.set_student_status(
                            student_id, 0
                        )

                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)

                else:

                    st.warning("Student Account: Inactive")

                    if st.button(
                        "🔓 Activate Student",
                        key=f"activate_{student_id}",
                        type="primary"
                    ):

                        success, message = student_service.set_student_status(
                            student_id, 1
                        )

                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)

                # DELETE STUDENT
                st.divider()

                st.markdown("### 🗑️ Delete Student")

                if st.button(
                    "🗑️ Delete Student",
                    key=f"delete_student_{student_id}",
                    type="secondary"
                ):

                    st.session_state[
                        f"confirm_delete_{student_id}"
                    ] = True

                    st.rerun()

                if st.session_state.get(
                    f"confirm_delete_{student_id}", False
                ):

                    st.warning(
                        f"Are you sure you want to permanently "
                        f"delete {name} ({enrollment})?"
                    )

                    st.error("This action cannot be undone.")

                    col1, col2 = st.columns(2)

                    with col1:

                        if st.button(
                            "Yes, Delete Permanently",
                            key=f"confirm_delete_yes_{student_id}",
                            type="primary"
                        ):

                            success, message = student_service.delete_student(
                                student_id
                            )

                            if success:

                                st.session_state[
                                    "student_deleted_message"
                                ] = message

                                st.session_state.pop(
                                    f"confirm_delete_{student_id}", None
                                )

                                st.session_state.pop(
                                    f"temp_password_{student_id}", None
                                )

                                st.rerun()

                            else:
                                st.error(message)

                    with col2:

                        if st.button(
                            "Cancel",
                            key=f"confirm_delete_no_{student_id}"
                        ):

                            st.session_state.pop(
                                f"confirm_delete_{student_id}", None
                            )

                            st.rerun()

                # EDIT STUDENT DETAILS
                st.divider()

                st.markdown("### ✏️ Edit Student Details")

                department_options = [
                    "Computer Science",
                    "Artificial Intelligence",
                    "Electronics",
                    "Mechanical",
                    "Civil",
                    "Electrical",
                    "Management",
                    "Other"
                ]

                if department and department not in department_options:
                    department_options.append(department)

                residence_options = [
                    "Hosteller",
                    "Day Scholar"
                ]

                if residence and residence not in residence_options:
                    residence_options.append(residence)

                with st.form(f"edit_student_{student_id}"):

                    new_name = st.text_input(
                        "Full Name",
                        value=name or ""
                    )

                    new_email = st.text_input(
                        "Email",
                        value=email or ""
                    )

                    new_phone = st.text_input(
                        "Phone Number",
                        value=phone or ""
                    )

                    new_department = st.selectbox(
                        "Department",
                        department_options,
                        index=(
                            department_options.index(department)
                            if department in department_options else 0
                        )
                    )

                    new_semester = st.selectbox(
                        "Semester",
                        [1, 2, 3, 4, 5, 6, 7, 8],
                        index=(
                            int(semester) - 1
                            if semester and 1 <= int(semester) <= 8
                            else 0
                        )
                    )

                    new_section = st.text_input(
                        "Section",
                        value=section or ""
                    )

                    new_residence = st.selectbox(
                        "Residence Type",
                        residence_options,
                        index=(
                            residence_options.index(residence)
                            if residence in residence_options else 0
                        )
                    )

                    update_button = st.form_submit_button(
                        "💾 Save Changes",
                        use_container_width=True,
                        type="primary"
                    )

                    if update_button:

                        if not new_name.strip():
                            st.error("Student name is required.")

                        elif not new_email.strip():
                            st.error("Email is required.")

                        elif not new_phone.strip():
                            st.error("Phone number is required.")

                        elif not new_section.strip():
                            st.error("Section is required.")

                        else:

                            success, message = student_service.update_student(
                                student_id=student_id,
                                full_name=new_name.strip(),
                                email=new_email.strip().lower(),
                                phone=new_phone.strip(),
                                department=new_department,
                                semester=new_semester,
                                section=new_section.strip(),
                                residence_type=new_residence
                            )

                            if success:
                                st.success(message)
                                st.rerun()
                            else:
                                st.error(message)

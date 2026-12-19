
import streamlit as st

from database import db
from services.student_service import student_service
from pathlib import Path
from services.auth_service import auth

def show_student_directory():

    st.subheader("🎓 Student Directory")

    if "student_deleted_message" in st.session_state:
        st.success(
            st.session_state.pop("student_deleted_message")
        )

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

    # Search
    search = st.text_input(
        "🔍 Search Student",
        placeholder="Enter name or enrollment number",
        key="student_search"
    )

    # Filters
    col1, col2 = st.columns(2)

    departments = sorted(set(
        row[5] for row in students if row[5]
    ))

    semesters = sorted(set(
        row[6] for row in students if row[6] is not None
    ))

    with col1:
        selected_department = st.selectbox(
            "Department",
            ["All"] + departments,
            key="student_department_filter"
        )

    with col2:
        selected_semester = st.selectbox(
            "Semester",
            ["All"] + semesters,
            key="student_semester_filter"
        )

    # Apply filters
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

    st.divider()

    st.write(
        f"Showing {len(filtered_students)} "
        f"of {len(students)} students"
    )

    if not filtered_students:
        st.warning("No matching students found.")
        return

        # Display students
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
            f"👤 {name} | {enrollment}"
        ):

                  # Student Photo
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

            st.write(f"**Student ID:** {student_id}")
            st.write(f"**Enrollment:** {enrollment}")


            # Password Reset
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
            if is_active:
                st.success("Active Student")

                if st.button(
                    "🔒 Deactivate Student",
                    key=f"deactivate_{student_id}"
                ):
                    success, message = student_service.set_student_status(
                        student_id,
                        0
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

            else:
                st.warning("Inactive Student")

                if st.button(
                    "🔓 Activate Student",
                    key=f"activate_{student_id}"
                ):
                    success, message = student_service.set_student_status(
                        student_id,
                        1
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

            # -----------------------------
            # Delete Student
            # -----------------------------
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

                st.error(
                    "This action cannot be undone."
                )

                col1, col2 = st.columns(2)

                with col1:
                    if st.button(
                        "Yes, Delete Permanently",
                        key=f"confirm_delete_yes_{student_id}",
                        type="primary"
                    ):
                        success, message = (
                            student_service.delete_student(student_id)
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
                    use_container_width=True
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


import streamlit as st
from pathlib import Path

from services.manager_service import manager_service


def show_manager_directory():

    st.subheader("👔 Manager Directory")

    managers = manager_service.get_all_managers()

    if not managers:
        st.info("No Managers registered yet.")
        return

    search = st.text_input(
        "🔍 Search Manager",
        placeholder="Search by name, email or Employee ID",
        key="manager_search"
    )

    selected_status = st.selectbox(
        "Account Status",
        ["All", "Active", "Inactive"],
        key="manager_status_filter"
    )

    filtered_managers = []

    for manager in managers:

        employee_id = manager[1] or ""
        name = manager[2] or ""
        email = manager[3] or ""

        search_text = (
            name + " " + email + " " + employee_id
        ).lower()

        if search.lower() not in search_text:
            continue

        if selected_status == "Active" and not manager[6]:
            continue

        if selected_status == "Inactive" and manager[6]:
            continue

        filtered_managers.append(manager)

    st.divider()

    st.write(
        f"Showing {len(filtered_managers)} "
        f"of {len(managers)} Managers"
    )

    if not filtered_managers:
        st.warning("No matching Managers found.")
        return

    for manager in filtered_managers:

        (
            manager_id,
            employee_id,
            name,
            email,
            phone,
            photo_path,
            is_active,
            created_at
        ) = manager

        status = "Active" if is_active else "Inactive"

        with st.expander(
            f"👤 {name} | {employee_id} | {status}"
        ):

            if photo_path and Path(photo_path).is_file():
                try:
                    st.image(
                        photo_path,
                        caption=name,
                        width=180
                    )
                except Exception as error:
                    print(
                        f"Invalid Manager photo for ID {manager_id}: {error}"
                    )
                    st.warning("Manager photo cannot be displayed.")
            else:
                st.warning("Manager photo not available.")

            st.write(f"**Manager ID:** {manager_id}")
            st.write(f"**Employee ID:** {employee_id}")
            st.write(f"**Email:** {email}")
            st.write(f"**Phone:** {phone or 'Not provided'}")
            st.write(f"**Account Status:** {status}")
            st.write(f"**Created At:** {created_at or 'Not available'}")

            # Edit Manager
            st.divider()
            st.markdown("### ✏️ Edit Manager Details")

            with st.form(f"edit_manager_{manager_id}"):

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

                update_button = st.form_submit_button(
                    "💾 Save Changes",
                    use_container_width=True
                )

                if update_button:

                    if not new_name.strip():
                        st.error("Manager name is required.")

                    elif not new_email.strip():
                        st.error("Manager email is required.")

                    else:

                        success, message = manager_service.update_manager(
                            manager_id=manager_id,
                            full_name=new_name,
                            email=new_email,
                            phone=new_phone
                        )

                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)

            # Activate / Deactivate
            st.divider()
            st.markdown("### ⚙️ Account Management")

            action_label = (
                "Deactivate Manager"
                if is_active
                else "Activate Manager"
            )

            confirm_key = f"confirm_manager_status_{manager_id}"

            if st.button(
                action_label,
                key=f"toggle_manager_{manager_id}",
                type="secondary"
            ):
                st.session_state[confirm_key] = True
                st.rerun()

            if st.session_state.get(confirm_key, False):

                new_status = 0 if is_active else 1

                st.warning(
                    f"Are you sure you want to "
                    f"{action_label.lower()} for {name}?"
                )

                col1, col2 = st.columns(2)

                with col1:
                    if st.button(
                        "Confirm",
                        key=f"confirm_status_yes_{manager_id}",
                        type="primary"
                    ):

                        success, message = (
                            manager_service.toggle_manager_status(
                                manager_id,
                                new_status
                            )
                        )

                        if success:
                            st.session_state.pop(confirm_key, None)
                            st.session_state[
                                "manager_status_message"
                            ] = message
                            st.rerun()
                        else:
                            st.error(message)

                with col2:
                    if st.button(
                        "Cancel",
                        key=f"confirm_status_no_{manager_id}"
                    ):
                        st.session_state.pop(confirm_key, None)
                        st.rerun()

            # Reset Password
            st.divider()
            st.markdown("### 🔐 Reset Manager Password")

            reset_key = f"confirm_manager_reset_{manager_id}"
            result_key = f"manager_reset_result_{manager_id}"

            if st.button(
                "Reset Password",
                key=f"reset_manager_{manager_id}",
                type="secondary"
            ):
                st.session_state[reset_key] = True
                st.rerun()

            if st.session_state.get(reset_key, False):

                st.warning(
                    f"Reset password for {name}? "
                    "The Manager will need to change it on next login."
                )

                col1, col2 = st.columns(2)

                with col1:
                    if st.button(
                        "Confirm Reset",
                        key=f"confirm_reset_yes_{manager_id}",
                        type="primary"
                    ):

                        success, result = (
                            manager_service.reset_manager_password(
                                manager_id
                            )
                        )

                        if success:
                            st.session_state.pop(reset_key, None)
                            st.session_state[result_key] = result
                            st.rerun()
                        else:
                            st.error(result)

                with col2:
                    if st.button(
                        "Cancel",
                        key=f"confirm_reset_no_{manager_id}"
                    ):
                        st.session_state.pop(reset_key, None)
                        st.rerun()

            if result_key in st.session_state:

                reset_result = st.session_state[result_key]

                st.success(
                    f"Password reset successful for "
                    f"{reset_result['manager_name']}."
                )

                st.warning(
                    "Share this temporary password securely. "
                    "It will be displayed only until you dismiss it."
                )

                st.code(
                    reset_result["temporary_password"],
                    language="text"
                )

                if st.button(
                    "Dismiss Temporary Password",
                    key=f"dismiss_reset_{manager_id}"
                ):
                    st.session_state.pop(result_key, None)
                    st.rerun()

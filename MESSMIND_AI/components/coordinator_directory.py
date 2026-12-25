
import streamlit as st

from database import db
from services.session_service import session
from services.coordinator_service import coordinator_service


def show_coordinator_directory():

    current_user = session.get_session()

    if not current_user:
        st.error("Please login again.")
        return

    role = current_user.get("role")
    user_id = current_user.get("id")

    if role not in ("Super Admin", "Manager"):
        st.error("You are not authorized to manage Coordinators.")
        return

    st.markdown("### 📋 Coordinator Directory")

    # Add Coordinator button
    if st.button("➕ Add New Coordinator", key="add_coordinator_directory"):
        st.session_state["show_coordinator_form"] = True
        st.rerun()

    # Role-based Coordinator access
    if role == "Super Admin":
        query = """
            SELECT
                u.id, u.employee_id, u.full_name, u.email,
                u.phone, u.photo, u.is_active, u.college_id,
                u.mess_id, m.full_name, ms.mess_name
            FROM users u
            LEFT JOIN users m
                ON u.created_by_manager_id = m.id
                AND m.role = 'Manager'
            LEFT JOIN messes ms ON u.mess_id = ms.id
            WHERE u.role = 'Coordinator'
            ORDER BY u.id DESC
        """
        coordinators = db.fetchall(query)

    else:
        query = """
            SELECT
                u.id, u.employee_id, u.full_name, u.email,
                u.phone, u.photo, u.is_active, u.college_id,
                u.mess_id, m.full_name, ms.mess_name
            FROM users u
            LEFT JOIN users m
                ON u.created_by_manager_id = m.id
                AND m.role = 'Manager'
            LEFT JOIN messes ms ON u.mess_id = ms.id
            WHERE u.role = 'Coordinator'
              AND u.created_by_manager_id = ?
            ORDER BY u.id DESC
        """
        coordinators = db.fetchall(query, (user_id,))

    # Search and filters
    col1, col2 = st.columns([2, 1])

    with col1:
        search = st.text_input(
            "🔍 Search Coordinator",
            placeholder="Name, Employee ID or Email",
            key="coordinator_search"
        )

    with col2:
        status_filter = st.selectbox(
            "Account Status",
            ["All", "Active", "Inactive"],
            key="coordinator_status_filter"
        )

    filtered = []

    for coordinator in coordinators:
        name = coordinator[2] or ""
        employee_id = coordinator[1] or ""
        email = coordinator[3] or ""

        searchable = f"{name} {employee_id} {email}".lower()

        if search and search.lower() not in searchable:
            continue

        is_active = bool(coordinator[6])

        if status_filter == "Active" and not is_active:
            continue

        if status_filter == "Inactive" and is_active:
            continue

        filtered.append(coordinator)

    st.caption(
        f"Showing {len(filtered)} of {len(coordinators)} Coordinators"
    )

    if not coordinators:
        st.info("No Coordinators registered yet.")
        return

    if not filtered:
        st.warning("No matching Coordinator found.")
        return

    # Coordinator profiles
    for coordinator in filtered:

        (
            coordinator_id,
            employee_id,
            full_name,
            email,
            phone,
            photo,
            is_active,
            college_id,
            mess_id,
            manager_name,
            mess_name
        ) = coordinator

        status = "🟢 Active" if is_active else "🔴 Inactive"

        with st.expander(
            f"👤 {full_name} | {employee_id} | {status}"
        ):

            col1, col2 = st.columns([1, 3])

            with col1:
                if photo:
                    try:
                        st.image(photo, width=130)
                    except Exception:
                        st.caption("Photo unavailable.")
                else:
                    st.caption("No photo uploaded.")

            with col2:
                st.write(f"**Full Name:** {full_name}")
                st.write(f"**Employee ID:** {employee_id}")
                st.write(f"**Email:** {email}")
                st.write(f"**Phone:** {phone or 'N/A'}")
                st.write(f"**Assigned Manager:** {manager_name or 'N/A'}")
                st.write(f"**Assigned Mess:** {mess_name or 'N/A'}")
                st.write(f"**College ID:** {college_id or 'N/A'}")
                st.write(f"**Mess ID:** {mess_id or 'N/A'}")
                st.write(f"**Status:** {status}")

            st.divider()

            # Edit Coordinator
            st.markdown("#### ✏️ Edit Coordinator Details")

            with st.form(key=f"edit_coordinator_{coordinator_id}"):

                new_name = st.text_input(
                    "Full Name",
                    value=full_name or ""
                )

                new_email = st.text_input(
                    "Email",
                    value=email or ""
                )

                new_phone = st.text_input(
                    "Phone",
                    value=phone or ""
                )

                update_submitted = st.form_submit_button(
                    "💾 Save Changes",
                    use_container_width=True
                )

                if update_submitted:
                    try:
                        result = coordinator_service.update_coordinator(
                            coordinator_id=coordinator_id,
                            full_name=new_name.strip(),
                            email=new_email.strip(),
                            phone=new_phone.strip()
                        )

                        if isinstance(result, tuple):
                            success, message = result
                            if success:
                                st.success(message)
                                st.rerun()
                            else:
                                st.error(message)
                        else:
                            st.success(
                                str(result or "Coordinator updated successfully.")
                            )
                            st.rerun()

                    except Exception as e:
                        st.error(f"Update failed: {e}")

            st.divider()

            # Activate / Deactivate
            st.markdown("#### 🔐 Account Status")

            confirm_key = f"confirm_coordinator_status_{coordinator_id}"

            if not st.session_state.get(confirm_key, False):

                if st.button(
                    "🔴 Deactivate Account" if is_active
                    else "🟢 Activate Account",
                    key=f"toggle_coordinator_{coordinator_id}"
                ):
                    st.session_state[confirm_key] = True
                    st.rerun()

            else:
                action = "deactivate" if is_active else "activate"

                st.warning(
                    f"Are you sure you want to {action} this Coordinator?"
                )

                confirm_col, cancel_col = st.columns(2)

                with confirm_col:
                    if st.button(
                        "Yes, Confirm",
                        key=f"confirm_status_{coordinator_id}",
                        use_container_width=True
                    ):
                        try:
                            result = coordinator_service.toggle_coordinator_status(
                                coordinator_id
                            )
                            st.session_state.pop(confirm_key, None)
                            st.success(
                                str(result or "Account status updated.")
                            )
                            st.rerun()

                        except Exception as e:
                            st.error(f"Status update failed: {e}")

                with cancel_col:
                    if st.button(
                        "Cancel",
                        key=f"cancel_status_{coordinator_id}",
                        use_container_width=True
                    ):
                        st.session_state.pop(confirm_key, None)
                        st.rerun()

            st.divider()

            # Reset Password
            st.markdown("#### 🔑 Reset Coordinator Password")

            password_confirm_key = (
                f"confirm_coordinator_password_{coordinator_id}"
            )

            password_result_key = (
                f"coordinator_password_result_{coordinator_id}"
            )

            if password_result_key in st.session_state:
                st.success("Temporary password generated successfully.")

                st.warning(
                    "Share these credentials securely. "
                    "The Coordinator must change the password during first login."
                )

                st.code(
                    st.session_state[password_result_key],
                    language=None
                )

                if st.button(
                    "Dismiss Credentials",
                    key=f"dismiss_password_{coordinator_id}"
                ):
                    st.session_state.pop(password_result_key, None)
                    st.rerun()

            elif not st.session_state.get(password_confirm_key, False):

                if st.button(
                    "🔄 Reset Password",
                    key=f"reset_password_{coordinator_id}"
                ):
                    st.session_state[password_confirm_key] = True
                    st.rerun()

            else:
                st.warning(
                    "Are you sure you want to reset this Coordinator's password?"
                )

                reset_col, cancel_col = st.columns(2)

                with reset_col:
                    if st.button(
                        "Yes, Reset Password",
                        key=f"confirm_password_reset_{coordinator_id}",
                        use_container_width=True
                    ):
                        try:
                            result = coordinator_service.reset_coordinator_password(
                                coordinator_id
                            )

                            st.session_state.pop(
                                password_confirm_key, None
                            )

                            if isinstance(result, tuple):
                                success, value = result
                                if not success:
                                    st.error(str(value))
                                else:
                                    st.session_state[password_result_key] = str(value)
                                    st.rerun()
                            else:
                                st.session_state[password_result_key] = str(result)
                                st.rerun()

                        except Exception as e:
                            st.error(f"Password reset failed: {e}")

                with cancel_col:
                    if st.button(
                        "Cancel",
                        key=f"cancel_password_reset_{coordinator_id}",
                        use_container_width=True
                    ):
                        st.session_state.pop(
                            password_confirm_key, None
                        )
                        st.rerun()

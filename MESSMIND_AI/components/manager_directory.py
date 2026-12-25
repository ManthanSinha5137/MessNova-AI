
import streamlit as st
from pathlib import Path

from services.manager_service import manager_service


def show_manager_directory():

    # --------------------------------
    # Premium Manager Directory CSS
    # --------------------------------
    st.markdown("""
        <style>
        .manager-directory-title {
            color: #C1D2CE !important;
            font-size: 25px;
            font-weight: 800;
            margin-bottom: 18px;
        }

        div[data-testid="stTextInput"] [data-testid="stWidgetLabel"] p,
        div[data-testid="stSelectbox"] [data-testid="stWidgetLabel"] p,
        div[data-testid="stTextInput"] label,
        div[data-testid="stSelectbox"] label {
            color: #C1D2CE !important;
            -webkit-text-fill-color: #C1D2CE !important;
            font-weight: 700 !important;
            font-size: 14px !important;
        }

        [data-testid="stTextInput"] input {
            color: #263A35 !important;
            background-color: #FFFFFF !important;
            border: 1px solid #E5B58F !important;
            border-radius: 8px !important;
        }

        [data-testid="stTextInput"] input::placeholder {
            color: #89938F !important;
            opacity: 1 !important;
        }

        [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
            background-color: #FFFFFF !important;
            border: 1px solid #E5B58F !important;
            border-radius: 8px !important;
        }

        [data-testid="stSelectbox"] div[data-baseweb="select"] span {
            color: #263A35 !important;
        }

        .manager-count {
            color: #29433C;
            background: #FFF4EA;
            border-left: 5px solid #E9853F;
            border-radius: 9px;
            padding: 13px 16px;
            margin: 12px 0 18px 0;
            font-size: 14px;
            font-weight: 650;
        }

        .manager-count strong {
            color: #D96D27;
            font-size: 16px;
        }

        [data-testid="stExpander"] {
            background-color: #FFFFFF !important;
            border: 1px solid #E9C5A8 !important;
            border-radius: 12px !important;
            margin-bottom: 12px !important;
        }

        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary p {
            color: #173B35 !important;
            font-weight: 750 !important;
        }

        [data-testid="stExpander"] details {
            background-color: #FFFFFF !important;
        }

        [data-testid="stExpander"] h3,
        [data-testid="stExpander"] h2 {
            color: #C86D2C !important;
        }

        div.stButton > button,
        div.stFormSubmitButton > button {
            border-radius: 8px !important;
            font-weight: 700 !important;
            transition: 0.2s ease;
        }

        div.stButton > button[kind="primary"],
        div.stFormSubmitButton > button {
            background-color: #E9853F !important;
            color: #FFFFFF !important;
            border: 1px solid #E9853F !important;
        }

        div.stButton > button[kind="primary"]:hover,
        div.stFormSubmitButton > button:hover {
            background-color: #D96D27 !important;
            border-color: #D96D27 !important;
        }

        div.stButton > button[kind="secondary"] {
            color: #29433C !important;
            border: 1px solid #DDA477 !important;
            background-color: #FFF9F4 !important;
        }

        [data-testid="stExpander"] p,
        [data-testid="stExpander"] label {
            color: #34443E;
        }

        [data-testid="stExpander"] hr {
            border-color: #F0D8C5 !important;
        }
        </style>
    """, unsafe_allow_html=True)

    # --------------------------------
    # Main Directory Card
    # --------------------------------
    with st.container(border=True):

        st.markdown(
            '<div class="manager-directory-title">'
            '👔 Manager Directory'
            '</div>',
            unsafe_allow_html=True
        )

        managers = manager_service.get_all_managers()

        if "manager_update_message" in st.session_state:
         st.success(st.session_state["manager_update_message"])
         st.session_state.pop("manager_update_message", None)

        if not managers:
            st.info("No Managers registered yet.")
            return

        # Search and Filter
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

        # --------------------------------
        # Filter Managers
        # --------------------------------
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

        st.markdown(
            f"""
            <div class="manager-count">
                Showing <strong>{len(filtered_managers)}</strong>
                of <strong>{len(managers)}</strong> Managers
            </div>
            """,
            unsafe_allow_html=True
        )

        if not filtered_managers:
            st.warning("No matching Managers found.")
            return

        # --------------------------------
        # Manager Profiles
        # --------------------------------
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

                # Manager Photo
                if photo_path and Path(photo_path).is_file():
                    try:
                        st.image(
                            photo_path,
                            caption=name,
                            width=180
                        )
                    except Exception as error:
                        print(
                            f"Invalid Manager photo for ID "
                            f"{manager_id}: {error}"
                        )
                        st.warning(
                            "Manager photo cannot be displayed."
                        )
                else:
                    st.warning("Manager photo not available.")

                # Manager Information
                st.markdown("### 👤 Manager Information")

                col1, col2 = st.columns(2)

                with col1:
                    st.write(f"**Manager ID:** {manager_id}")
                    st.write(f"**Employee ID:** {employee_id}")
                    st.write(f"**Email:** {email}")

                with col2:
                    st.write(
                        f"**Phone:** {phone or 'Not provided'}"
                    )
                    st.write(f"**Account Status:** {status}")
                    st.write(
                        f"**Created At:** "
                        f"{created_at or 'Not available'}"
                    )

                # --------------------------------
                # Edit Manager
                # --------------------------------
                st.divider()

                st.markdown("### ✏️ Edit Manager Details")

                mess_lookup = {}

                for mess in manager_service.get_available_messes():

                    try:
                        mess_id = mess["id"]
                        mess_name = mess["mess_name"]
                    except (TypeError, IndexError, KeyError):
                        mess_id = mess[0]
                        mess_name = mess[1]

                    mess_lookup[mess_id] = mess_name

                current_mess_id = (
                    manager_service.get_manager_mess_id(manager_id)
                )

                if not mess_lookup:
                    st.warning("No Mess options are available.")
                elif current_mess_id not in mess_lookup:
                    st.warning(
                        "This Manager has no valid Mess assignment. "
                        "Please select a Mess below."
                    )

                if mess_lookup:

                    mess_ids = list(mess_lookup.keys())

                    default_index = (
                        mess_ids.index(current_mess_id)
                        if current_mess_id in mess_ids
                        else 0
                    )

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

                        new_mess_id = st.selectbox(
                            "🏢 Assigned Mess",
                            options=mess_ids,
                            index=default_index,
                            format_func=lambda value: mess_lookup[value]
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

                                success, message = (
                                    manager_service.update_manager(
                                        manager_id=manager_id,
                                        full_name=new_name,
                                        email=new_email,
                                        phone=new_phone,
                                        mess_id=new_mess_id
                                    )
                                )

                            if success:
                              st.session_state["manager_update_message"] = message
                              st.rerun()
                            else:
                                st.error(message)
                # --------------------------------
                # Account Management
                # --------------------------------
                st.divider()

                st.markdown("### ⚙️ Account Management")

                action_label = (
                    "Deactivate Manager"
                    if is_active
                    else "Activate Manager"
                )

                confirm_key = (
                    f"confirm_manager_status_{manager_id}"
                )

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
                                st.session_state.pop(
                                    confirm_key, None
                                )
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
                            st.session_state.pop(
                                confirm_key, None
                            )
                            st.rerun()

                # --------------------------------
                # Reset Manager Password
                # --------------------------------
                st.divider()

                st.markdown("### 🔐 Reset Manager Password")

                reset_key = (
                    f"confirm_manager_reset_{manager_id}"
                )
                result_key = (
                    f"manager_reset_result_{manager_id}"
                )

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
                        "The Manager will need to change it "
                        "on next login."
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
                                st.session_state.pop(
                                    reset_key, None
                                )
                                st.session_state[result_key] = result
                                st.rerun()
                            else:
                                st.error(result)

                    with col2:
                        if st.button(
                            "Cancel",
                            key=f"confirm_reset_no_{manager_id}"
                        ):
                            st.session_state.pop(
                                reset_key, None
                            )
                            st.rerun()

                # --------------------------------
                # Temporary Password Result
                # --------------------------------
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

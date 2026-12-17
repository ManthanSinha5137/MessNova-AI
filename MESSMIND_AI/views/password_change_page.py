import streamlit as st

from services.auth_service import auth
from services.session_service import session


def show_password_change_page(user):

    st.title("🔐 Change Your Password")

    st.warning(
        "Your password was reset by the administrator. "
        "You must create a new password before continuing."
    )

    with st.form("mandatory_password_change"):

        new_password = st.text_input(
            "New Password",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm New Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Update Password",
            use_container_width=True
        )

    st.caption(
        "Password must have at least 12 characters, "
        "one uppercase letter, one lowercase letter, "
        "one number and one special character."
    )

    if submitted:

        if not new_password or not confirm_password:
            st.error("Please fill in both password fields.")
            return

        if new_password != confirm_password:
            st.error("Passwords do not match.")
            return

        success, message = auth.change_password(
            user["id"],
            new_password
        )

        if success:
            user["must_change_password"] = 0
            session.create_session(user)

            st.success("Password updated successfully! 🎉")
            st.rerun()

        else:
            st.error(message)
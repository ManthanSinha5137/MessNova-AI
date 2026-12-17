
import streamlit as st

from services.auth_service import auth
from services.otp_service import otp_service


def show_login():
    """Display Login and Email OTP Verification"""

    st.title("🍽️ MessNova AI")

    # Check whether password verification is already completed
    otp_pending_user = st.session_state.get("otp_pending_user")

    # ---------------------------------
    # STEP 1: EMAIL AND PASSWORD LOGIN
    # ---------------------------------

    if not otp_pending_user:

        st.subheader("Welcome Back 👋")

        with st.form("login_form"):

            email = st.text_input(
                "📧 Email",
                placeholder="Enter your email"
            )

            password = st.text_input(
                "🔒 Password",
                type="password",
                placeholder="Enter your password"
            )

            remember = st.checkbox("Remember Me")

            login_button = st.form_submit_button("🚀 Login")

        if login_button:

            if not email or not password:
                st.warning("Please enter both email and password.")
                return

            success, result = auth.login_user(
                email=email,
                password=password,
                remember=remember
            )

            if success:

                st.session_state["otp_pending_user"] = result

                st.success("OTP sent to your registered email.")

                st.rerun()

            else:
                st.error(result)

    # ---------------------------------
    # STEP 2: EMAIL OTP VERIFICATION
    # ---------------------------------

    else:

        st.subheader("🔐 Email Verification")

        st.info(
            f"An OTP has been sent to: "
            f"{otp_pending_user['email']}"
        )

        st.caption("Enter the 6-digit OTP. It expires in 5 minutes.")

        with st.form("otp_verification_form"):

            entered_otp = st.text_input(
                "Enter 6-digit OTP",
                max_chars=6,
                placeholder="123456"
            )

            verify_button = st.form_submit_button(
                "✅ Verify OTP"
            )

        if verify_button:

            if not entered_otp:
                st.warning("Please enter the OTP.")
                return

            success, message = auth.verify_login_otp(
                otp_pending_user,
                entered_otp.strip()
            )

            if success:

                st.session_state.pop("otp_pending_user", None)

                st.success("Login successful!")

                st.rerun()

            else:
                st.error(message)

        # ---------------------------------
        # RESEND OTP
        # ---------------------------------

        if st.button("🔄 Resend OTP"):

            success, message = otp_service.send_otp(
                otp_pending_user["id"],
                otp_pending_user["email"]
            )

            if success:
                st.success(message)
            else:
                st.warning(message)

        # ---------------------------------
        # CANCEL OTP VERIFICATION
        # ---------------------------------

        if st.button("⬅️ Back to Login"):

            st.session_state.pop("otp_pending_user", None)

            st.rerun()

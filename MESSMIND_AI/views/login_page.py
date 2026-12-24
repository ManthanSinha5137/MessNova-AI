
import streamlit as st

from services.auth_service import auth
from services.otp_service import otp_service


def show_login():

    # ==========================================
    # PAGE STYLING
    # ==========================================

    st.markdown(
        """
        <style>

        /* PAGE BACKGROUND */
        .stApp {
            background:
                linear-gradient(
                    rgba(3, 25, 30, 0.78),
                    rgba(3, 25, 30, 0.88)
                ),
                url("https://www.collegebatch.com/static/clg-gallery/university-of-engineering-management-jaipur-226965.webp");

            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }

        .block-container {
            padding-top: 3rem;
            max-width: 1100px;
        }

        /* BRANDING */
        .brand-heading {
            color: #FFFFFF;
            text-align: center;
            font-size: 42px;
            font-weight: 900;
            letter-spacing: 1px;
            margin-bottom: 5px;
        }

        .brand-description {
            color: #DCEAE7;
            text-align: center;
            font-size: 15px;
            margin-bottom: 28px;
        }

        /* LOGIN HEADINGS */
        .login-heading {
            color: #FFFFFF !important;
            font-size: 27px;
            font-weight: 800;
            margin-bottom: 5px;
        }

        .login-description {
            color: #E5EFEB !important;
            font-size: 14px;
            margin-bottom: 20px;
        }

        /* LOGIN FORM */
        [data-testid="stForm"] {
            background: rgba(255, 255, 255, 0.97);
            padding: 28px;
            border-radius: 18px;
            border: 1px solid rgba(255,255,255,0.35);
            box-shadow: 0 12px 35px rgba(0,0,0,0.30);
        }

        /* FORM LABELS */
        [data-testid="stForm"] label,
        [data-testid="stForm"] p {
            color: #173E3A !important;
            font-weight: 600 !important;
        }

        /* INPUT FIELDS */
        [data-testid="stTextInput"] input {
            background: #FFFFFF !important;
            color: #173E3A !important;
            border: 1px solid #C9D8D3 !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
        }

        [data-testid="stSelectbox"] div,
        [data-testid="stSelectbox"] input {
            color: #173E3A !important;
        }

        /* FORM BUTTONS */
        [data-testid="stFormSubmitButton"] button {
            background: #E87524 !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 9px !important;
            font-weight: 800 !important;
            min-height: 45px;
        }

        [data-testid="stFormSubmitButton"] button:hover {
            background: #C95D13 !important;
        }

        /* NORMAL BUTTONS */
        [data-testid="stButton"] button {
            background: #E87524 !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 9px !important;
            font-weight: 800 !important;
            min-height: 45px;
        }

        [data-testid="stButton"] button:hover {
            background: #C95D13 !important;
            color: #FFFFFF !important;
        }

        /* DISABLED BUTTON VISIBILITY */
        [data-testid="stFormSubmitButton"] button:disabled,
        [data-testid="stButton"] button:disabled {
            background-color: #C95D13 !important;
            color: #FFFFFF !important;
            opacity: 1 !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }

        /* OTP CAPTIONS */
        [data-testid="stCaptionContainer"] p {
            color: #FFFFFF !important;
            font-size: 14px !important;
            font-weight: 600 !important;
        }

        /* GENERAL MARKDOWN */
        [data-testid="stMarkdownContainer"] p {
            color: #FFFFFF;
        }

        /* FOOTER */
        .footer-text {
            color: #DCEAE7;
            text-align: center;
            font-size: 12px;
            margin-top: 25px;
        }

        /* ALERT BOX DESIGN */
        div[data-testid="stAlert"] {
            background: #173E3A !important;
            background-color: #173E3A !important;
            border: 2px solid #E87524 !important;
            border-radius: 12px !important;
            opacity: 1 !important;
        }

        div[data-testid="stAlert"] > div {
            background: transparent !important;
        }

        div[data-testid="stAlert"] p,
        div[data-testid="stAlert"] span,
        div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            font-weight: 700 !important;
            opacity: 1 !important;
        }

        div[data-testid="stAlert"] svg {
            color: #FFFFFF !important;
        }

        /* SUCCESS, ERROR AND WARNING */
        div[data-testid="stAlert"][kind="success"],
        div[data-testid="stAlert"][kind="error"],
        div[data-testid="stAlert"][kind="warning"] {
            background: #173E3A !important;
            border-color: #E87524 !important;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    # ==========================================
    # BRANDING
    # ==========================================

    st.markdown(
        '<div class="brand-heading">🍽️ MessNova AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand-description">'
        'SMART MESS MANAGEMENT PLATFORM'
        '</div>',
        unsafe_allow_html=True
    )

    # ==========================================
    # CHECK OTP PENDING
    # ==========================================

    otp_pending_user = st.session_state.get(
        "otp_pending_user"
    )

    # ==========================================
    # LOGIN PAGE
    # ==========================================

    if not otp_pending_user:

        left, center, right = st.columns([1, 1.5, 1])

        with center:

            st.markdown(
                '<div class="login-heading">'
                'Welcome Back 👋'
                '</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="login-description">'
                'Login to access your MessNova AI dashboard.'
                '</div>',
                unsafe_allow_html=True
            )

            with st.form("login_form"):

                email = st.text_input(
                    "Email Address",
                    placeholder="Enter your registered email"
                )

                col1, col2 = st.columns(2)

                with col1:
                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Enter password"
                    )

                with col2:
                    selected_role = st.selectbox(
                        "Login As",
                        [
                            "Super Admin",
                            "Manager",
                            "Coordinator",
                            "Student"
                        ]
                    )

                remember = st.checkbox("Remember Me")

                login_button = st.form_submit_button(
                    "LOGIN",
                    use_container_width=True
                )

            if login_button:

                if not email.strip() or not password:

                    st.error(
                        "Please enter both email and password."
                    )

                else:

                    success, result = auth.login_user(
                        email.strip().lower(),
                        password,
                        remember,
                        selected_role=selected_role
                    )

                    if success:

                        st.session_state[
                            "otp_pending_user"
                        ] = result

                        st.rerun()

                    else:

                        st.error(result)

    # ==========================================
    # OTP VERIFICATION PAGE
    # ==========================================

    else:

        left, center, right = st.columns([1, 1.5, 1])

        with center:

            st.markdown(
                '<div class="login-heading">'
                '🔐 Email Verification'
                '</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="login-description">'
                'Verify your identity to continue.'
                '</div>',
                unsafe_allow_html=True
            )

            st.write(
                f"OTP sent to: {otp_pending_user['email']}"
            )

            # ==================================
            # COMPLETE OTP WHITE BLOCK
            # ==================================

            with st.container(border=True):

                st.caption(
                    f"Logging in as: {otp_pending_user['role']}"
                )

                st.caption(
                    "Enter the 6-digit OTP. It expires in 5 minutes."
                )

                # OTP INPUT AND VERIFY BUTTON
                with st.form("otp_verification_form"):

                    entered_otp = st.text_input(
                        "Enter OTP",
                        max_chars=6,
                        placeholder="Enter your 6-digit OTP"
                    )

                    verify_button = st.form_submit_button(
                        "VERIFY OTP",
                        use_container_width=True
                    )

                if verify_button:

                    if (
                        not entered_otp.strip().isdigit()
                        or len(entered_otp.strip()) != 6
                    ):

                        st.error(
                            "Please enter a valid 6-digit OTP."
                        )

                    else:

                        success, message = auth.verify_login_otp(
                            otp_pending_user,
                            entered_otp.strip()
                        )

                        if success:

                            st.session_state.pop(
                                "otp_pending_user",
                                None
                            )

                            st.success(message)
                            st.rerun()

                        else:

                            st.error(message)

                # DIVIDER
                st.divider()

                # TWO ORANGE BUTTONS INSIDE SAME WHITE BLOCK
                col1, col2 = st.columns(2)

                with col1:

                    if st.button(
                        "🔄 Resend OTP",
                        use_container_width=True,
                        key="resend_otp_button"
                    ):

                        success, message = otp_service.send_otp(
                            otp_pending_user["id"],
                            otp_pending_user["email"]
                        )

                        if success:
                            st.success(message)

                        else:
                            st.error(message)

                with col2:

                    if st.button(
                        "← Back to Login",
                        use_container_width=True,
                        key="back_to_login_button"
                    ):

                        st.session_state.pop(
                            "otp_pending_user",
                            None
                        )

                        st.rerun()

    # ==========================================
    # FOOTER
    # ==========================================

    st.markdown(
        '<div class="footer-text">'
        '© 2026 MessNova AI | Smart Mess Optimization Platform'
        '</div>',
        unsafe_allow_html=True
    )

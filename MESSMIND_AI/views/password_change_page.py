
import streamlit as st

from services.auth_service import auth
from services.session_service import session


def show_password_change_page(user):

    # ==========================================
    # BLACK + PURPLE PREMIUM THEME
    # ==========================================

    st.markdown("""
    <style>

    /* Main application background */
    .stApp {
        background:
            radial-gradient(ellipse at 10% 15%,
                rgba(112, 45, 190, 0.24), transparent 38%),
            radial-gradient(ellipse at 90% 85%,
                rgba(83, 35, 150, 0.22), transparent 40%),
            linear-gradient(135deg, #08070e 0%, #100b1c 48%, #08070e 100%);
        background-attachment: fixed;
    }

    /* Remove unnecessary top spacing */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1050px;
    }

    /* Background decorative glow */
    .security-background {
        position: relative;
        overflow: hidden;
    }

    /* Header */
    .security-brand {
        text-align: center;
        margin-bottom: 30px;
    }

    .brand-name {
        font-size: 15px;
        font-weight: 800;
        letter-spacing: 4px;
        color: #c084fc;
        text-transform: uppercase;
    }

    .brand-line {
        width: 65px;
        height: 3px;
        background: linear-gradient(90deg, #9333ea, #d8b4fe);
        border-radius: 20px;
        margin: 12px auto;
        box-shadow: 0 0 15px rgba(168, 85, 247, 0.8);
    }

    /* Hero section */
    .security-hero {
        text-align: center;
        margin-bottom: 30px;
    }

    .security-icon {
        width: 92px;
        height: 92px;
        border-radius: 27px;
        margin: 0 auto 20px auto;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 43px;
        background: linear-gradient(145deg, #321052, #170b29);
        border: 1px solid rgba(192, 132, 252, 0.5);
        box-shadow:
            0 0 30px rgba(147, 51, 234, 0.28),
            inset 0 0 20px rgba(168, 85, 247, 0.12);
    }

    .hero-title {
        font-size: clamp(28px, 4vw, 39px);
        font-weight: 850;
        letter-spacing: -1px;
        background: linear-gradient(90deg, #ffffff, #d8b4fe, #a855f7);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 10px;
    }

    .hero-description {
        font-size: 14px;
        color: #a99bbd;
        line-height: 1.7;
    }

    /* Main glass card */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(
            145deg,
            rgba(35, 23, 51, 0.94),
            rgba(16, 12, 26, 0.96)
        );
        border: 1px solid rgba(168, 85, 247, 0.30);
        border-radius: 22px;
        box-shadow:
            0 20px 65px rgba(0, 0, 0, 0.45),
            0 0 35px rgba(147, 51, 234, 0.09);
        padding: 28px;
    }

    /* Card headings */
    .card-heading {
        color: #f3e8ff;
        font-size: 22px;
        font-weight: 800;
        margin-bottom: 6px;
    }

    .card-subheading {
        color: #a99bbd;
        font-size: 13px;
        margin-bottom: 23px;
    }

    /* Input labels */
    div[data-testid="stTextInput"] label {
        color: #e9d5ff !important;
        font-weight: 650 !important;
    }

    /* Input fields */
    div[data-testid="stTextInput"] input {
        background: #130e20 !important;
        color: #ffffff !important;
        border: 1px solid #49305f !important;
        border-radius: 11px !important;
        min-height: 47px;
    }

    div[data-testid="stTextInput"] input:focus {
        border-color: #a855f7 !important;
        box-shadow: 0 0 0 2px rgba(168, 85, 247, 0.18) !important;
    }

    /* Show password checkbox */
    div[data-testid="stCheckbox"] label {
        color: #c4b5d5 !important;
        font-size: 13px;
    }

    /* Password requirements */
    .requirements-box {
        background: linear-gradient(
            135deg,
            rgba(88, 28, 135, 0.20),
            rgba(35, 20, 52, 0.55)
        );
        border: 1px solid rgba(168, 85, 247, 0.27);
        border-radius: 15px;
        padding: 19px;
        margin: 15px 0 20px 0;
    }

    .requirements-title {
        color: #e9d5ff;
        font-size: 15px;
        font-weight: 800;
        margin-bottom: 12px;
    }

    .requirement-item {
        color: #c4b5d5;
        font-size: 13px;
        line-height: 2;
    }

    .requirement-dot {
        color: #c084fc;
        font-weight: 900;
        margin-right: 8px;
    }

    /* Submit button */
    div[data-testid="stFormSubmitButton"] button {
        background: linear-gradient(100deg, #7e22ce, #a855f7, #9333ea) !important;
        color: #ffffff !important;
        border: 1px solid rgba(216, 180, 254, 0.35) !important;
        border-radius: 12px !important;
        min-height: 50px;
        font-size: 15px;
        font-weight: 800;
        box-shadow: 0 6px 24px rgba(147, 51, 234, 0.28);
        transition: all 0.25s ease;
    }

    div[data-testid="stFormSubmitButton"] button:hover {
        box-shadow: 0 8px 32px rgba(168, 85, 247, 0.48);
        border-color: #d8b4fe !important;
    }

    /* Notice */
    .security-notice {
        background: rgba(168, 85, 247, 0.09);
        border: 1px solid rgba(168, 85, 247, 0.30);
        border-left: 4px solid #a855f7;
        border-radius: 12px;
        padding: 16px 18px;
        margin-bottom: 22px;
        color: #e9d5ff;
        font-size: 13px;
        line-height: 1.7;
    }

    .notice-heading {
        font-weight: 800;
        color: #d8b4fe;
        margin-bottom: 4px;
    }

    /* Footer */
    .security-footer {
        text-align: center;
        color: #776987;
        font-size: 12px;
        margin-top: 28px;
        letter-spacing: 0.5px;
    }

    /* Streamlit alerts */
    div[data-testid="stAlert"] {
        border-radius: 12px;
    }

    /* Responsive */
    @media (max-width: 768px) {
        .block-container {
            padding: 1rem 1rem 2rem 1rem;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            padding: 18px;
        }

        .security-icon {
            width: 76px;
            height: 76px;
            font-size: 35px;
        }
    }

    </style>
    """, unsafe_allow_html=True)

    # ==========================================
    # BRANDING
    # ==========================================

    st.markdown("""
    <div class="security-brand">
        <div class="brand-name">MESSNOVA AI</div>
        <div class="brand-line"></div>
    </div>
    """, unsafe_allow_html=True)

    # ==========================================
    # HERO SECTION
    # ==========================================

    st.markdown("""
    <div class="security-hero">
        <div class="security-icon">🛡️</div>
        <div class="hero-title">Secure Your Account</div>
        <div class="hero-description">
            Your security matters. Create a strong new password<br>
            to continue your MessNova AI experience.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ==========================================
    # MANDATORY PASSWORD NOTICE
    # ==========================================

    st.markdown("""
    <div class="security-notice">
        <div class="notice-heading">
            ⚠️ ACTION REQUIRED — PASSWORD UPDATE
        </div>
        Your password was reset by the administrator.
        For account security, you must create a new password
        before accessing your dashboard.
    </div>
    """, unsafe_allow_html=True)

    # ==========================================
    # PASSWORD FORM CARD
    # ==========================================

    with st.container(border=True):

        st.markdown("""
        <div class="card-heading">Create New Password</div>
        <div class="card-subheading">
            Set a strong password that keeps your account protected.
        </div>
        """, unsafe_allow_html=True)

        show_password = st.checkbox(
            "Show passwords",
            key="show_change_password"
        )

        password_type = "default" if show_password else "password"

        with st.form("mandatory_password_change"):

            new_password = st.text_input(
                "New Password",
                type=password_type,
                placeholder="Enter your new password",
            )

            confirm_password = st.text_input(
                "Confirm New Password",
                type=password_type,
                placeholder="Re-enter your new password",
            )

            st.markdown("""
            <div class="requirements-box">
                <div class="requirements-title">
                    🔐 PASSWORD SECURITY REQUIREMENTS
                </div>
                <div class="requirement-item">
                    <span class="requirement-dot">✦</span>
                    Minimum 12 characters
                </div>
                <div class="requirement-item">
                    <span class="requirement-dot">✦</span>
                    At least one uppercase letter (A-Z)
                </div>
                <div class="requirement-item">
                    <span class="requirement-dot">✦</span>
                    At least one lowercase letter (a-z)
                </div>
                <div class="requirement-item">
                    <span class="requirement-dot">✦</span>
                    At least one number (0-9)
                </div>
                <div class="requirement-item">
                    <span class="requirement-dot">✦</span>
                    At least one special character (!@#$...)
                </div>
            </div>
            """, unsafe_allow_html=True)

            submitted = st.form_submit_button(
                "🔒  UPDATE PASSWORD",
                use_container_width=True
            )

    # ==========================================
    # PASSWORD UPDATE LOGIC
    # ==========================================

    if submitted:

        if not new_password or not confirm_password:
            st.error("Please fill in both password fields.")

        elif new_password != confirm_password:
            st.error("Passwords do not match.")

        else:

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

    # ==========================================
    # FOOTER
    # ==========================================

    st.markdown("""
    <div class="security-footer">
        🔒 SECURE ACCESS &nbsp; • &nbsp; POWERED BY MESSNOVA AI
        <br><br>
        Your account security is our priority.
    </div>
    """, unsafe_allow_html=True)

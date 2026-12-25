
import streamlit as st
from html import escape

from services.session_service import session
from database import db


def show_sidebar(role=None):

    user = session.get_session()

    if not user:
        return

    user_id = user.get("id")
    name = escape(str(user.get("name", "User")))
    email = escape(str(user.get("email", "Not available")))

    # Keep the actual logged-in role separate
    user_role = str(user.get("role", "User"))
    display_role = escape(user_role)

    # FETCH ACCOUNT DETAILS + ASSIGNED MESS NAME
    account = db.fetchone("""
        SELECT
            u.employee_id,
            u.college_id,
            u.mess_id,
            m.mess_name
        FROM users u
        LEFT JOIN messes m
            ON u.mess_id = m.id
        WHERE u.id = ?
    """, (user_id,))

    employee_id = "Not assigned"
    college_id = "Not assigned"
    mess_id = "Not assigned"
    mess_name = "Not assigned"

    if account:
        employee_id = account[0] or "Not assigned"
        college_id = account[1] or "Not assigned"
        mess_id = account[2] or "Not assigned"
        mess_name = account[3] or "Not assigned"

    employee_id = escape(str(employee_id))
    college_id = escape(str(college_id))
    mess_id = escape(str(mess_id))
    mess_name = escape(str(mess_name))
    account_id = escape(str(user_id))

    # SHOW ASSIGNED MESS ONLY FOR MANAGER
    assigned_mess_html = ""

    if user_role == "Manager":
        assigned_mess_html = (
            f'<p><b>🍽️ Assigned Mess</b><br>{mess_name}</p>'
        )

    # SIDEBAR CSS
    st.markdown("""
    <style>

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #103F3A 0%,
            #0B292D 100%
        ) !important;
        border-right: 1px solid rgba(232,117,36,0.35);
    }

    [data-testid="stSidebar"] {
        height: 100vh !important;
    }

    [data-testid="stSidebar"] [data-testid="stSidebarContent"] {
        height: 100vh !important;
        overflow-y: auto !important;
        overflow-x: hidden !important;
        scroll-behavior: smooth !important;
        padding-bottom: 30px !important;
    }

    [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
        padding-bottom: 30px !important;
    }

    [data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.22);
    }

    .sidebar-brand {
        font-size: 23px;
        font-weight: 900;
        color: #FFFFFF;
        padding: 8px 0;
    }

    .sidebar-subtitle {
        color: #B9D8CD;
        font-size: 10px;
        letter-spacing: 2px;
        font-weight: 700;
    }

    .sidebar-profile {
        background: rgba(255,255,255,0.10);
        border: 1px solid rgba(255,255,255,0.20);
        border-radius: 15px;
        padding: 15px;
        margin: 12px 0;
    }

    .sidebar-profile p {
        color: #FFFFFF !important;
        font-size: 12px;
        line-height: 1.7;
        overflow-wrap: anywhere;
        margin-bottom: 10px;
    }

    .sidebar-profile b {
        color: #FDBA74 !important;
        font-size: 12px;
    }

    [data-testid="stSidebar"] .stButton button {
        background: #F97316 !important;
        color: white !important;
        border: 2px solid #FDBA74 !important;
        border-radius: 11px;
        font-size: 15px;
        font-weight: 800;
        padding: 11px;
    }

    [data-testid="stSidebar"] .stButton button:hover {
        background: #C2410C !important;
        border-color: white !important;
    }

    </style>
    """, unsafe_allow_html=True)

    # SIDEBAR CONTENT
    with st.sidebar:

        # BRAND
        st.markdown(
            """
            <div class="sidebar-brand">🍽️ MessNova AI</div>
            <div class="sidebar-subtitle">
                SMART MESS MANAGEMENT
            </div>
            """,
            unsafe_allow_html=True
        )

        st.divider()

        # ACCOUNT PROFILE
        st.markdown("### 👤 Account Profile")

        st.markdown(
            f"""
            <div class="sidebar-profile">
                <p><b>👤 Name</b><br>{name}</p>
                <p><b>📧 Email</b><br>{email}</p>
                <p><b>🔐 Role</b><br>{display_role}</p>
                <p><b>🆔 Account ID</b><br>{account_id}</p>
                <p><b>💼 Employee ID</b><br>{employee_id}</p>
                <p><b>🎓 College ID</b><br>{college_id}</p>
                <p><b>🍽️ Mess ID</b><br>{mess_id}</p>
                {assigned_mess_html}
            </div>
            """,
            unsafe_allow_html=True
        )

        st.divider()

        # NAVIGATION
        st.markdown("### 🧭 Navigation")
        st.caption("Your Management Workspace")

        st.divider()

        # SESSION CONTROL
        st.markdown(
            """
            <div style="
                color: #FDBA74;
                font-size: 12px;
                font-weight: 800;
                margin-top: 12px;
                margin-bottom: 8px;
            ">
                🔒 SESSION CONTROL
            </div>
            """,
            unsafe_allow_html=True
        )

        # LOGOUT BUTTON
        logout_key = (
            "super_admin_sidebar_logout"
            if user_role == "Super Admin"
            else "global_sidebar_logout"
        )

        if st.button(
            "🚪 Logout",
            key=logout_key,
            use_container_width=True,
            type="primary"
        ):
            session.logout(clear_remember=True)
            st.rerun()

        st.divider()

        # FOOTER
        st.caption("MessNova AI • Secure Portal")
        st.caption("© 2026 All Rights Reserved")

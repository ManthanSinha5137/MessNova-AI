
import streamlit as st
from pathlib import Path
from html import escape
from components.mess_menu_upload import show_mess_menu_upload
from components.coordinator_announcements import show_coordinator_announcements

from database import db
from services.session_service import session


def show_coordinator_dashboard():

    # -------------------------
    # SESSION VALIDATION
    # -------------------------

    user = session.get_session()

    if not user or user.get("role") != "Coordinator":
        st.error("Unauthorized access.")
        st.stop()

    coordinator_id = user.get("id")

    # -------------------------
    # FETCH COORDINATOR
    # -------------------------

    coordinator = db.fetchone(
        """
        SELECT
            u.full_name,
            u.employee_id,
            u.email,
            u.phone,
            u.photo,
            u.college_id,
            u.mess_id,
            u.created_by_manager_id,
            m.mess_name,
            m.capacity
        FROM users u
        LEFT JOIN messes m ON u.mess_id = m.id
        WHERE u.id = ?
          AND u.role = 'Coordinator'
          AND u.is_active = 1
        """,
        (coordinator_id,)
    )

    if not coordinator:
        st.error("Coordinator profile not found or account inactive.")
        st.stop()

    (
        name, employee_id, email, phone, photo,
        college_id, mess_id, manager_id,
        mess_name, capacity
    ) = coordinator

    if not all([college_id, mess_id, manager_id, mess_name]):
        st.error("Your Mess or Manager assignment is incomplete.")
        st.stop()

    # -------------------------
    # VERIFY MESS OWNERSHIP
    # -------------------------

    manager = db.fetchone(
        """
        SELECT full_name, employee_id, email, phone
        FROM users
        WHERE id = ?
          AND role = 'Manager'
          AND college_id = ?
          AND mess_id = ?
          AND is_active = 1
        """,
        (manager_id, college_id, mess_id)
    )

    if not manager:
        st.error("Assigned Manager could not be verified.")
        st.stop()

    manager_name, manager_employee_id, manager_email, manager_phone = manager

    # -------------------------
    # STUDENT STATISTICS
    # -------------------------

    stats = db.fetchone(
        """
        SELECT
            COUNT(*),
            SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END)
        FROM users
        WHERE role = 'Student'
          AND college_id = ?
          AND mess_id = ?
        """,
        (college_id, mess_id)
    )

    total_students = stats[0] or 0
    active_students = stats[1] or 0
    inactive_students = total_students - active_students

    # -------------------------
    # PREMIUM PURPLE THEME
    # -------------------------

    st.markdown(
        """
        <style>

        .stApp {
            background:
                radial-gradient(
                    ellipse at 10% 5%,
                    rgba(105, 54, 190, 0.20),
                    transparent 38%
                ),
                radial-gradient(
                    ellipse at 90% 80%,
                    rgba(85, 45, 160, 0.15),
                    transparent 40%
                ),
                #090711;
            color: #F5F0FF;
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(
                180deg,
                #171027 0%,
                #0C0916 100%
            ) !important;
            border-right: 1px solid rgba(168, 119, 255, 0.25);
        }

        [data-testid="stSidebar"] > div:first-child {
            background: transparent;
        }

        [data-testid="stSidebar"] [data-testid="stSidebarContent"] {
            height: 100vh;
            overflow-y: auto;
            padding-bottom: 25px;
        }

        .coord-brand {
            font-size: 24px;
            font-weight: 900;
            color: #FFFFFF;
            padding: 10px 0 2px 0;
        }

        .coord-brand-sub {
            color: #B99BFF;
            font-size: 10px;
            letter-spacing: 2px;
            font-weight: 800;
        }

        .coord-profile {
            background: rgba(130, 85, 205, 0.12);
            border: 1px solid rgba(178, 135, 255, 0.25);
            border-radius: 17px;
            padding: 15px;
            margin: 12px 0;
        }

        .coord-profile p {
            color: #EEE7FF;
            font-size: 12px;
            line-height: 1.7;
            overflow-wrap: anywhere;
            margin-bottom: 9px;
        }

        .coord-profile b {
            color: #C5A4FF;
        }

        .coord-hero {
            padding: 32px;
            border-radius: 23px;
            background: linear-gradient(
                120deg,
                #171027,
                #35205F,
                #6034A0
            );
            border: 1px solid rgba(193, 158, 255, 0.30);
            box-shadow: 0 12px 40px rgba(65, 30, 120, 0.25);
            margin-bottom: 25px;
        }

        .coord-hero h1 {
            color: white;
            font-size: 31px;
            font-weight: 850;
            margin-bottom: 8px;
        }

        .coord-hero p {
            color: #E0D0FF;
            margin-bottom: 3px;
        }

        .coord-card {
            background: linear-gradient(
                145deg,
                rgba(85, 54, 135, 0.20),
                rgba(28, 20, 45, 0.85)
            );
            border: 1px solid rgba(168, 119, 255, 0.22);
            border-radius: 18px;
            padding: 22px;
            min-height: 125px;
        }

        .coord-card-label {
            color: #BBA8DF;
            font-size: 13px;
        }

        .coord-card-value {
            color: #FFFFFF;
            font-size: 30px;
            font-weight: 850;
            margin-top: 9px;
        }

        .coord-info {
            background: rgba(90, 55, 145, 0.12);
            border: 1px solid rgba(168, 119, 255, 0.22);
            border-radius: 17px;
            padding: 20px;
            margin-bottom: 12px;
        }

        .coord-info-label {
            color: #B99BFF;
            font-size: 12px;
            font-weight: 800;
            letter-spacing: 1px;
        }

        .coord-info-value {
            color: #FFFFFF;
            font-size: 21px;
            font-weight: 750;
            margin-top: 7px;
        }

        [data-testid="stSidebar"] .stButton button {
            background: linear-gradient(90deg, #713CC5, #9858E8);
            color: white;
            border: 1px solid #B98BFF;
            border-radius: 11px;
            font-weight: 800;
        }

        [data-testid="stSidebar"] .stButton button:hover {
            background: #54269B;
            border-color: white;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    # -------------------------
    # COORDINATOR SIDEBAR
    # -------------------------

    with st.sidebar:

        st.markdown(
            """
            <div class="coord-brand">🍽️ MessNova AI</div>
            <div class="coord-brand-sub">
                COORDINATOR WORKSPACE
            </div>
            """,
            unsafe_allow_html=True
        )

        st.divider()

        st.markdown("### 👤 Coordinator Profile")

        if photo and Path(photo).is_file():
            st.image(photo, width=115)

        st.markdown(
            f"""
            <div class="coord-profile">
                <p><b>👤 Name</b><br>{escape(str(name))}</p>
                <p><b>🆔 Employee ID</b><br>
                    {escape(str(employee_id or "Not assigned"))}</p>
                <p><b>📧 Email</b><br>{escape(str(email))}</p>
                <p><b>📱 Phone</b><br>
                    {escape(str(phone or "Not provided"))}</p>
                <p><b>🍽️ Assigned Mess</b><br>
                    {escape(str(mess_name))}</p>
                <p><b>🔢 Mess ID</b><br>{mess_id}</p>
                <p><b>🔐 Role</b><br>Coordinator</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("### 👨‍💼 Reporting Manager")

        st.markdown(
            f"""
            <div class="coord-profile">
                <p><b>Name</b><br>
                    {escape(str(manager_name))}</p>
                <p><b>Employee ID</b><br>
                    {escape(str(manager_employee_id or "Not assigned"))}</p>
                <p><b>Email</b><br>
                    {escape(str(manager_email))}</p>
                <p><b>Phone</b><br>
                    {escape(str(manager_phone or "Not provided"))}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.divider()

        st.markdown("### 🧭 Navigation")
        st.caption("Coordinator Operations")

        st.divider()

        st.markdown("### 🔒 Session Control")

        if st.button(
            "🚪 Logout",
            key="coordinator_logout",
            use_container_width=True
        ):
            session.logout(clear_remember=True)
            st.rerun()

        st.divider()
        st.caption("MessNova AI • Secure Coordinator Portal")
        st.caption("© 2026 All Rights Reserved")

    # -------------------------
    # WELCOME HEADER
    # -------------------------

    st.markdown(
        f"""
        <div class="coord-hero">
            <h1>Welcome back, {escape(str(name))}! 👋</h1>
            <p>Coordinator Dashboard | MessNova AI</p>
            <p>Manage your assigned mess operations from one workspace.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # -------------------------
    # ASSIGNED MESS
    # -------------------------

    st.subheader("🍽️ Assigned Mess")

    st.markdown(
        f"""
        <div class="coord-info">
            <div class="coord-info-label">YOUR OPERATIONAL UNIT</div>
            <div class="coord-info-value">
                🍽️ {escape(str(mess_name))}
            </div>
            <p>Mess ID: {mess_id}</p>
            <p>Capacity: {
                escape(str(capacity))
                if capacity is not None else "Not specified"
            }</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # -------------------------
    # STUDENT STATISTICS
    # -------------------------

    st.subheader("📊 Student Overview")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown(
            f"""
            <div class="coord-card">
                <div class="coord-card-label">TOTAL STUDENTS</div>
                <div class="coord-card-value">{total_students}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with c2:
        st.markdown(
            f"""
            <div class="coord-card">
                <div class="coord-card-label">ACTIVE STUDENTS</div>
                <div class="coord-card-value">{active_students}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with c3:
        st.markdown(
            f"""
            <div class="coord-card">
                <div class="coord-card-label">INACTIVE STUDENTS</div>
                <div class="coord-card-value">{inactive_students}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # -------------------------
    # QUICK OVERVIEW
    # -------------------------

    st.subheader("⚡ Operational Overview")

    q1, q2 = st.columns(2)

    with q1:
        st.markdown(
            """
            <div class="coord-info">
                <div class="coord-info-label">WEEKLY MEAL PLANNER</div>
                <div class="coord-info-value">📅 Coming Next</div>
                <p>Manage Monday to Sunday meal schedules.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with q2:
        st.markdown(
            """
            <div class="coord-info">
                <div class="coord-info-label">FOOD ANNOUNCEMENTS</div>
                <div class="coord-info-value">📢 Coming Next</div>
                <p>Publish menu changes and special meal updates.</p>
            </div>
            """,
            unsafe_allow_html=True
        )


    # -------------------------
    # PDF MENU MANAGEMENT
    # -------------------------

    st.divider()

    show_mess_menu_upload(
        college_id=college_id,
        mess_id=mess_id,
        coordinator_id=coordinator_id
    )

    # -------------------------
    # FOOD ANNOUNCEMENTS
    # -------------------------

    st.divider()

    show_coordinator_announcements(
        college_id=college_id,
        mess_id=mess_id,
        coordinator_id=coordinator_id
    )

    st.caption(
        "MessNova AI • Coordinator Portal • "
        "Operations restricted to your assigned Mess."
    )
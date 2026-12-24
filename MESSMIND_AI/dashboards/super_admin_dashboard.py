
import streamlit as st
from datetime import datetime

from components.sidebar import show_sidebar
from components.metrics import show_metric_cards
from database import db

from components.cards import show_quick_actions
from components.cards import show_recent_activity
from components.charts import show_user_distribution

from components.student_form import show_student_form
from components.student_directory import show_student_directory
from components.manager_form import show_manager_form
from components.manager_directory import show_manager_directory


def show_super_admin_dashboard():

    # ==========================================
    # PREMIUM DASHBOARD STYLING
    # ==========================================

    st.markdown(
        """
        <style>

        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

        /* =====================================
           BACKGROUND
        ===================================== */

        .stApp {
            background: transparent !important;
            font-family: 'Inter', sans-serif;
        }

        [data-testid="stAppViewContainer"] {
            background: transparent !important;
            position: relative;
        }

        [data-testid="stAppViewContainer"]::before {
            content: "";
            position: fixed;
            inset: 0;

            background:
                linear-gradient(
                    rgba(5, 20, 25, 0.78),
                    rgba(5, 25, 29, 0.86)
                ),
                url("https://www.collegebatch.com/static/clg-gallery/university-of-engineering-management-jaipur-226965.webp")
                center center / cover no-repeat;

            z-index: 0;
            pointer-events: none;
        }

        [data-testid="stAppViewContainer"] > .main {
            position: relative;
            z-index: 1;
            background: transparent !important;
        }

        [data-testid="stAppViewContainer"] > .main > .block-container {
            padding-top: 0.6rem !important;
            padding-bottom: 2rem !important;
            max-width: 1450px;
        }

        .block-container {
            max-width: 1450px;
            padding-top: 1.5rem;
            padding-bottom: 3rem;
        }

        /* =====================================
           SIDEBAR
        ===================================== */

        [data-testid="stSidebar"] {
            background: #103F3A !important;
            z-index: 2;
        }

        /* =====================================
   LUXURY EXECUTIVE GOLD WELCOME HEADER
===================================== */

.admin-hero {
    position: relative;
    isolation: isolate;
    display: block;
    width: 100%;
    box-sizing: border-box;
    overflow: hidden;
    min-height: 245px;
    padding: 40px 38px;
    margin-bottom: 30px;
    border-radius: 23px;
    border: 1px solid rgba(220, 183, 132, 0.48);

    background:
        radial-gradient(circle at 90% 10%, rgba(218, 171, 112, 0.20), transparent 35%),
        linear-gradient(120deg, #092D29 0%, #12483D 55%, #092B29 100%);

    box-shadow:
        0 18px 45px rgba(0, 0, 0, 0.35),
        inset 0 1px 0 rgba(255, 255, 255, 0.12);
}

.admin-hero::before {
    content: "";
    position: absolute;
    width: 270px;
    height: 270px;
    right: -85px;
    top: -130px;
    border-radius: 50%;
    border: 1px solid rgba(226, 190, 143, 0.22);
    box-shadow:
        0 0 0 25px rgba(226, 190, 143, 0.035),
        0 0 0 55px rgba(226, 190, 143, 0.025),
        0 0 0 85px rgba(226, 190, 143, 0.015);
}

.admin-hero::after {
    content: "";
    position: absolute;
    width: 150px;
    height: 150px;
    left: 48%;
    bottom: -115px;
    border-radius: 50%;
    background: rgba(218, 171, 112, 0.06);
}

.hero-content {
    position: relative;
    z-index: 2;
    display: block;
    width: 100%;
    visibility: visible;
    opacity: 1;
}

.hero-tag {
    display: inline-block;
    padding: 9px 16px;
    margin-bottom: 21px;
    border-radius: 30px;
    border: 1px solid rgba(224, 177, 116, 0.42);
    background: rgba(224, 177, 116, 0.12);
    color: #F1C995 !important;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
}

.admin-hero h1 {
    margin: 0 0 12px 0;
    color: #FFFFFF !important;
    font-size: 37px;
    font-weight: 900;
    letter-spacing: -1.1px;
    line-height: 1.25;
    text-shadow: 0 3px 15px rgba(0, 0, 0, 0.22);
}

.admin-hero h1 span {
    color: #E9BD86 !important;
}

.admin-hero p {
    margin: 6px 0;
    color: #D6E6DF !important;
    font-size: 14px;
    line-height: 1.6;
}

.hero-date {
    display: inline-block;
    margin-top: 19px !important;
    padding: 10px 15px;
    border-radius: 10px;
    border: 1px solid rgba(226, 190, 143, 0.28);
    background: rgba(0, 0, 0, 0.20);
    color: #E9C99F !important;
    font-size: 12px !important;
    font-weight: 700;
    letter-spacing: 0.4px;
}

        /* Decorative Gold Circle */

        .admin-hero::before {
            content: "";
            position: absolute;

            width: 270px;
            height: 270px;

            right: -85px;
            top: -130px;

            border-radius: 50%;
            border: 1px solid rgba(226, 190, 143, 0.22);

            box-shadow:
                0 0 0 25px rgba(226, 190, 143, 0.035),
                0 0 0 55px rgba(226, 190, 143, 0.025),
                0 0 0 85px rgba(226, 190, 143, 0.015);
        }

        .admin-hero::after {
            content: "";
            position: absolute;

            width: 150px;
            height: 150px;

            left: 48%;
            bottom: -115px;

            border-radius: 50%;
            background: rgba(218, 171, 112, 0.06);
        }

        /* Header Content */

        .hero-content {
            position: relative;
            z-index: 2;

            display: block;
            width: 100%;

            visibility: visible;
            opacity: 1;
        }

        /* Executive Portal Badge */

        .hero-tag {
            display: inline-block;

            padding: 9px 16px;
            margin-bottom: 21px;

            border-radius: 30px;
            border: 1px solid rgba(224, 177, 116, 0.42);

            background: rgba(224, 177, 116, 0.12);

            color: #F1C995 !important;

            font-size: 11px;
            font-weight: 800;
            letter-spacing: 2px;
        }

        /* Main Heading */

        .admin-hero h1 {
            margin: 0 0 12px 0;

            color: #FFFFFF !important;

            font-size: 37px;
            font-weight: 900;
            letter-spacing: -1.1px;
            line-height: 1.25;

            text-shadow: 0 3px 15px rgba(0, 0, 0, 0.22);
        }

        .admin-hero h1 span {
            color: #E9BD86 !important;
        }

        /* Description */

        .admin-hero p {
            margin: 6px 0;

            color: #D6E6DF !important;

            font-size: 14px;
            line-height: 1.6;
        }

        /* Date and Security Status */

        .hero-date {
            display: inline-block;

            margin-top: 19px !important;
            padding: 10px 15px;

            border-radius: 10px;
            border: 1px solid rgba(226, 190, 143, 0.28);

            background: rgba(0, 0, 0, 0.20);

            color: #E9C99F !important;

            font-size: 12px !important;
            font-weight: 700;
            letter-spacing: 0.4px;
        }

        /* =====================================
           SECTION HEADINGS
        ===================================== */

        .section-heading {
            color: #F39A55 !important;
            font-size: 24px;
            font-weight: 850;
            margin: 8px 0 5px 0;
        }

        .section-description {
            color: #C1D2CE !important;
            font-size: 13px;
            margin-bottom: 18px;
        }

        /* =====================================
           METRIC CARDS
        ===================================== */

        [data-testid="stMetric"] {
            background: linear-gradient(
                145deg,
                rgba(20, 69, 62, 0.96),
                rgba(12, 45, 45, 0.96)
            );

            padding: 20px;
            border-radius: 17px;

            border: 1px solid rgba(232, 117, 36, 0.35);

            box-shadow: 0 7px 20px rgba(0, 0, 0, 0.18);

            transition: transform 0.2s ease;
        }

        [data-testid="stMetric"]:hover {
            transform: translateY(-3px);
            border-color: #E87524;
        }

        [data-testid="stMetricLabel"] {
            color: #D6E9E2 !important;
            font-weight: 700;
        }

        [data-testid="stMetricValue"] {
            color: #FFFFFF !important;
            font-weight: 900;
        }

        /* =====================================
           CONTENT CONTAINERS
        ===================================== */

        [data-testid="stVerticalBlockBorderWrapper"] {
            background: rgba(12, 35, 37, 0.78);
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 17px;
        }

        /* =====================================
           BUTTONS
        ===================================== */

        .stButton button {
            border-radius: 10px;
            font-weight: 700;
            transition: all 0.2s ease;
        }

        .stButton button:hover {
            border-color: #E87524;
            color: #F39A55;
            transform: translateY(-1px);
        }

        /* =====================================
           EXPANDERS
        ===================================== */

        [data-testid="stExpander"] {
            border-radius: 12px;
            border: 1px solid rgba(232, 117, 36, 0.28);
            background: rgba(15, 43, 43, 0.65);
        }

        /* =====================================
           INPUTS
        ===================================== */

        .stTextInput input,
        .stSelectbox div[data-baseweb="select"] {
            border-radius: 9px;
        }

        /* =====================================
           DIVIDERS
        ===================================== */

        hr {
            border-color: rgba(232, 117, 36, 0.30);
            margin-top: 25px;
            margin-bottom: 25px;
        }

        /* =====================================
           FOOTER
        ===================================== */

        .admin-footer {
            text-align: center;
            padding: 25px 15px;

            color: #B5C9C3;
            font-size: 12px;

            border-top: 1px solid rgba(255, 255, 255, 0.12);
            margin-top: 30px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    # ==========================================
    # SIDEBAR
    # ==========================================

    show_sidebar(role="Super Admin")

    # ==========================================
    # SUCCESS MESSAGES
    # ==========================================

    if "student_created_message" in st.session_state:
        st.success(
            st.session_state.pop("student_created_message")
        )

    if "manager_created_message" in st.session_state:

        manager_data = st.session_state.pop(
            "manager_created_message"
        )

        st.success("Manager account created successfully!")

        with st.container(border=True):

            st.subheader("🔐 Manager Login Credentials")

            st.write("Employee ID")
            st.code(manager_data["employee_id"])

            st.write("Temporary Password")
            st.code(manager_data["temporary_password"])

            st.warning(
                "Share these credentials securely with the Manager. "
                "The Manager must change the password during first login."
            )

    if "manager_status_message" in st.session_state:
        st.success(
            st.session_state.pop("manager_status_message")
        )

    # ==========================================
    # LUXURY EXECUTIVE GOLD WELCOME HEADER
    # ==========================================

    current_date = datetime.now().strftime("%d %B %Y")

    st.markdown(
        f"""
        <div class="admin-hero">
            <div class="hero-content">
                <div class="hero-tag">
                    ✦ MESSNOVA AI &nbsp;•&nbsp; EXECUTIVE PORTAL
                </div>
                <h1>
                    Welcome Back,<br>
                    <span>Super Administrator 👑</span>
                </h1>
                <p>Your command center for intelligent mess operations.</p>
                <p class="hero-date">
                    ◷ {current_date}
                    &nbsp;&nbsp; | &nbsp;&nbsp;
                    ✧ SYSTEM SECURED
                </p>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ==========================================
    # DATABASE STATISTICS
    # ==========================================

    students = db.fetchone(
        "SELECT COUNT(*) FROM users WHERE role='Student'"
    )[0]

    managers = db.fetchone(
        "SELECT COUNT(*) FROM users WHERE role='Manager'"
    )[0]

    coordinators = db.fetchone(
        "SELECT COUNT(*) FROM users WHERE role='Coordinator'"
    )[0]

    admins = db.fetchone(
        "SELECT COUNT(*) FROM users WHERE role='Super Admin'"
    )[0]

    total_users = students + managers + coordinators + admins

    # ==========================================
    # DASHBOARD OVERVIEW
    # ==========================================

    st.markdown(
        '<div class="section-heading">📊 Dashboard Overview</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Monitor registered users and platform administration statistics.'
        '</div>',
        unsafe_allow_html=True
    )

    show_metric_cards(
        students,
        managers,
        coordinators,
        admins
    )

    st.metric(
        label="👥 Total Registered Users",
        value=total_users
    )

    st.divider()

    # ==========================================
    # QUICK ACTIONS
    # ==========================================

    show_quick_actions()

    st.divider()

    # ==========================================
    # USER ANALYTICS
    # ==========================================

    st.markdown(
        '<div class="section-heading">📈 Platform Analytics</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">📊 User Distribution</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="section-description">'
            'Registered User Access Across Different Platform Roles'
            '</div>',
            unsafe_allow_html=True
        )

        show_user_distribution(
            students,
            managers,
            coordinators,
            admins
        )

    # ==========================================
    # RECENT ACTIVITY
    # ==========================================

    st.markdown(
        '<div class="section-heading">📋 Recent Activity</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Stay informed about recent platform activities and updates.'
        '</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        show_recent_activity()

    st.divider()

    # ==========================================
    # STUDENT MANAGEMENT
    # ==========================================

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">🎓 Student Management</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="section-description">'
            'Register, search, view and manage student accounts.'
            '</div>',
            unsafe_allow_html=True
        )

        show_student_directory()

        if st.session_state.get("show_student_form", False):

            st.divider()
            st.subheader("➕ Register New Student")

            show_student_form()

    st.divider()

    # ==========================================
    # MANAGER MANAGEMENT
    # ==========================================

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">👨‍💼 Manager Management</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="section-description">'
            'Create, search and manage Manager accounts and access.'
            '</div>',
            unsafe_allow_html=True
        )

        show_manager_directory()

        if st.session_state.get("show_manager_form", False):

            st.divider()
            st.subheader("➕ Register New Manager")

            show_manager_form()

    # ==========================================
    # FOOTER
    # ==========================================

    st.markdown(
        """
        <div class="admin-footer">
            🍽️ <b>MessNova AI</b> — Smart Mess Optimization Platform
            <br><br>
            Secure Administration &nbsp; • &nbsp;
            Smart Analytics &nbsp; • &nbsp;
            Better Management
            <br><br>
            © 2026 MessNova AI
        </div>
        """,
        unsafe_allow_html=True
    )

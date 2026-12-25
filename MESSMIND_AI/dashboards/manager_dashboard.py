
import streamlit as st
from html import escape

from services.session_service import session
from components.coordinator_form import show_coordinator_form
from database import db
from components.coordinator_directory import show_coordinator_directory

def show_manager_dashboard():

    # ---------------------------------
    # Manager Authorization
    # ---------------------------------

    current_user = session.get_session()

    if not current_user or current_user.get("role") != "Manager":
        st.error("Access denied. Manager login required.")
        return

    manager_id = current_user["id"]
    manager_name = escape(str(current_user.get("name", "Manager")))
    manager_email = escape(str(current_user.get("email", "")))

    # ---------------------------------
    # Manager Information
    # ---------------------------------

    manager_data = db.fetchone("""
       SELECT
           u.employee_id,
           u.college_id,
           u.mess_id,
           m.mess_name
FROM users u
LEFT JOIN messes m ON u.mess_id = m.id
WHERE u.id = ? AND u.role = 'Manager'
    """, (manager_id,))

    if not manager_data:
        st.error("Manager account could not be found.")
        return

    employee_id = manager_data[0] or "N/A"
    college_id = manager_data[1] or "N/A"
    mess_id = manager_data[2] or "N/A"
    mess_name = manager_data[3] or "N/A"

    # ---------------------------------
    # Coordinator Statistics
    # ---------------------------------

    stats = db.fetchone("""
        SELECT
            COUNT(*),
            SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END),
            SUM(CASE WHEN is_active = 0 THEN 1 ELSE 0 END)
        FROM users
        WHERE role = 'Coordinator'
          AND created_by_manager_id = ?
    """, (manager_id,))

    total = stats[0] or 0
    active = stats[1] or 0
    inactive = stats[2] or 0

    # ---------------------------------
    # CSS - Premium Fresh Food Theme
    # ---------------------------------

    st.markdown("""
    <style>

    /* Main application */

    .stApp {
        background: #FFF8F0;
        color: #243247;
    }

    [data-testid="stAppViewContainer"] {
        background: #FFF8F0;
    }

    .block-container {
        padding-top: 1.2rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1500px;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    /* Main headings */

    h1, h2, h3, h4 {
        color: #174C45 !important;
    }

    .stApp p,
    .stApp label {
        color: #475569;
    }

    /* Sidebar */

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #0F766E 0%,
            #115E59 100%
        );
        border-right: 1px solid #0D9488;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label {
        color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.25);
    }

    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
        color: #D1FAE5 !important;
    }

    /* Sidebar profile card */

    .profile-card {
        background: rgba(255,255,255,0.13);
        border: 1px solid rgba(255,255,255,0.25);
        border-radius: 15px;
        padding: 16px;
        margin: 12px 0;
    }

    .profile-card p {
        color: #FFFFFF !important;
        font-size: 13px;
        line-height: 1.8;
        overflow-wrap: anywhere;
    }

    /* Buttons */

    .stButton > button {
        background: #EA580C;
        color: #FFFFFF !important;
        border: none;
        border-radius: 10px;
        font-weight: 700;
        padding: 10px 15px;
        transition: all 0.25s ease;
    }

    .stButton > button:hover {
        background: #C2410C;
        color: #FFFFFF !important;
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(194,65,12,0.25);
    }

    [data-testid="stSidebar"] .stButton > button {
    background: #F97316 !important;
    color: #FFFFFF !important;
    border: 2px solid #FDBA74 !important;
    border-radius: 12px;
    font-size: 16px;
    font-weight: 800;
    padding: 12px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.18);
}

[data-testid="stSidebar"] .stButton > button:hover {
    background: #C2410C !important;
    color: #FFFFFF !important;
    border-color: #FFFFFF !important;
    transform: translateY(-2px);
}

    /* Welcome banner */

    .hero {
        position: relative;
        overflow: hidden;
        padding: 34px;
        border-radius: 22px;
        background: linear-gradient(
            120deg,
            #0F766E,
            #0D9488,
            #EA580C
        );
        color: #FFFFFF;
        margin: 0 0 28px 0;
        box-shadow: 0 12px 30px rgba(15,118,110,0.18);
        animation: fadeIn 0.7s ease;
    }

    .hero h1 {
        color: #FFFFFF !important;
        font-size: 34px;
        margin-bottom: 10px;
    }

    .hero h3 {
        color: #FFF7ED !important;
        margin-top: 18px;
    }

    .hero p {
        color: #FFFFFF !important;
        font-size: 16px;
    }

    .hero-tag {
        display: inline-block;
        background: rgba(255,255,255,0.18);
        border: 1px solid rgba(255,255,255,0.3);
        padding: 7px 14px;
        border-radius: 30px;
        color: #FFFFFF;
        font-size: 13px;
        margin-bottom: 14px;
    }

    /* Section headings */

    .section-heading {
        font-size: 24px;
        font-weight: 800;
        color: #174C45;
        margin-top: 28px;
        margin-bottom: 16px;
    }

    .section-description {
        color: #64748B;
        font-size: 14px;
        margin-top: -10px;
        margin-bottom: 18px;
    }

    /* Statistics cards */

    .stat-card {
        background: #FFFFFF;
        padding: 22px;
        border-radius: 17px;
        border: 1px solid #FED7AA;
        border-bottom: 4px solid #EA580C;
        box-shadow: 0 5px 18px rgba(51,65,85,0.07);
        transition: all 0.3s ease;
        animation: fadeIn 0.7s ease;
        min-height: 145px;
    }

    .stat-card:hover {
        transform: translateY(-6px);
        box-shadow: 0 12px 25px rgba(234,88,12,0.14);
    }

    .stat-card .stat-icon {
        font-size: 25px;
    }

    .stat-card h3 {
        color: #475569 !important;
        font-size: 14px;
        font-weight: 600;
        margin-top: 8px;
    }

    .stat-card h1 {
        color: #EA580C !important;
        font-size: 36px;
        margin: 5px 0;
    }

    .stat-card p {
        color: #64748B !important;
        font-size: 12px;
    }

    /* Food gallery */

    .food-card {
        background: #FFFFFF;
        border: 1px solid #FED7AA;
        border-radius: 15px;
        padding: 12px;
        margin-bottom: 15px;
        box-shadow: 0 5px 16px rgba(51,65,85,0.06);
        transition: all 0.3s ease;
    }

    .food-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 22px rgba(234,88,12,0.13);
    }

    .food-title {
        color: #174C45;
        font-weight: 700;
        font-size: 15px;
        margin-top: 9px;
    }

    .food-description {
        color: #64748B;
        font-size: 12px;
        margin-top: 4px;
    }

    [data-testid="stImage"] img {
        border-radius: 13px;
    }

    /* Expanders */

    [data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid #FED7AA;
        border-radius: 14px;
    }

    [data-testid="stExpander"] summary {
        color: #174C45;
        font-weight: 700;
    }

    /* Input fields */

    .stTextInput input,
    .stTextArea textarea {
        background: #FFFFFF;
        color: #1E293B;
        border-radius: 9px;
        border: 1px solid #CBD5E1;
    }

    /* Animation */

    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(12px);
        }

        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    /* Mobile responsiveness */

    @media (max-width: 768px) {
        .hero {
            padding: 23px;
        }

        .hero h1 {
            font-size: 25px;
        }

        .section-heading {
            font-size: 20px;
        }

        .stat-card {
            padding: 15px;
        }
    }

    </style>
    """, unsafe_allow_html=True)

    # ---------------------------------
    # Sidebar - Manager Profile
    # ---------------------------------

    with st.sidebar:

        st.markdown("# 🍽️ MessNova AI")
        st.caption("SMART MESS MANAGEMENT")

        st.divider()

        st.markdown("### 👨‍💼 Manager Profile")

        st.markdown(
            f"""
            <div class="profile-card">
                <p><b>👤 Name</b><br>{manager_name}</p>
                <p><b>🆔 Employee ID</b><br>{escape(str(employee_id))}</p>
                <p><b>📧 Email</b><br>{manager_email}</p>
                <p><b>🎓 College ID</b><br>{escape(str(college_id))}</p>
                <p><b>🍽️ Assigned Mess</b><br>{escape(str(mess_name))}</p>
                <p><b>🍽️ Mess ID</b><br>{escape(str(mess_id))}</p>
                <p><b>🔐 Role</b><br>Manager</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.divider()

        st.markdown("### 🧭 Navigation")
        st.caption("Manager Workspace")

        st.divider()

        if st.button(
            "🚪 Logout",
            use_container_width=True,
            type="primary",
            key="manager_logout_button"
        ):
            session.logout(clear_remember=True)
            st.rerun()

        st.divider()
        st.caption("MessNova AI • Manager Portal")
        st.caption("© 2026 All Rights Reserved")

    # ---------------------------------
    # Welcome Banner
    # ---------------------------------

    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-tag">✨ MANAGER CONTROL CENTER</div>
            <h1>👋 Welcome, {manager_name}!</h1>
            <p>
                Manage your mess operations, coordinate your team
                and make everyday food management smarter.
            </p>
            <h3>🍲 Good Food. Smart Management.</h3>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ---------------------------------
    # Statistics
    # ---------------------------------

    st.markdown(
        '<div class="section-heading">📊 Team Overview</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'A quick overview of the Coordinators created by you.'
        '</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-icon">👥</div>
                <h3>Total Coordinators</h3>
                <h1>{total}</h1>
                <p>Your team members</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-icon">🟢</div>
                <h3>Active Coordinators</h3>
                <h1>{active}</h1>
                <p>Currently active</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-icon">🔴</div>
                <h3>Inactive Coordinators</h3>
                <h1>{inactive}</h1>
                <p>Currently inactive</p>
            </div>
            """,
            unsafe_allow_html=True
        )
    # ---------------------------------
    # Food Gallery
    # ---------------------------------

    st.markdown(
        '<div class="section-heading">🍽️ Food & Mess Experience</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Fresh food, healthy meals and a better mess experience.'
        '</div>',
        unsafe_allow_html=True
    )

    food_items = [
        (
            "🥗 Healthy Salad",
            "Fresh vegetables and balanced nutrition.",
            "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=700"
        ),
        (
            "🍛 Indian Thali",
            "A wholesome traditional Indian meal.",
            "https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=700"
        ),
        (
            "🍜 Noodles",
            "A delicious meal for food lovers.",
            "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=700"
        ),
        (
            "🍕 Fresh Pizza",
            "A popular favourite for special occasions.",
            "https://images.unsplash.com/photo-1513104890138-7c749659a591?w=700"
        ),
        (
            "🥪 Sandwich",
            "A quick and tasty snack option.",
            "https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=700"
        ),
        (
            "🍓 Fresh Fruits",
            "Fresh fruits for a healthy lifestyle.",
            "https://images.unsplash.com/photo-1490474418585-ba9bad8fd0ea?w=700"
        )
    ]

    for row_start in range(0, len(food_items), 3):

        gallery_columns = st.columns(3)

        for column, item in zip(
            gallery_columns,
            food_items[row_start:row_start + 3]
        ):

            title, description, image_url = item

            with column:

                st.image(
                    image_url,
                    use_container_width=True
                )

                st.markdown(f"**{title}**")
                st.caption(description)

        # ==========================================
    # COORDINATOR MANAGEMENT
    # ==========================================

    st.divider()

    st.markdown(
        '<div class="section-heading">👨‍💼 Coordinator Management</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Create, search, view and manage your assigned Coordinators.'
        '</div>',
        unsafe_allow_html=True
    )

    # Coordinator creation success message
    created_message = st.session_state.get(
        "coordinator_created_message"
    )

    if created_message:

        st.success("Coordinator created successfully!")

        with st.container(border=True):

            st.subheader("🔐 Coordinator Login Credentials")

            st.write("Employee ID")
            st.code(created_message["employee_id"])

            st.write("Temporary Password")
            st.code(created_message["temporary_password"])

            st.warning(
                "Save these credentials securely. "
                "Coordinator must change the password after first login."
            )

            if st.button(
                "Dismiss Login Details",
                key="dismiss_coordinator_credentials"
            ):
                st.session_state.pop(
                    "coordinator_created_message",
                    None
                )
                st.rerun()

    # Coordinator Directory
    show_coordinator_directory()

    # Coordinator Creation Form
    if st.session_state.get("show_coordinator_form", False):

        st.divider()

        st.subheader("➕ Register New Coordinator")

        show_coordinator_form()
    # ---------------------------------
    # Footer
    # ---------------------------------

    st.divider()

    st.markdown(
        """
        <div style="
            text-align:center;
            padding:15px;
            color:#64748B;
            font-size:13px;
        ">
            🍽️ <b>MessNova AI</b><br>
            Smart Mess Optimization Platform<br>
            © 2026 All Rights Reserved
        </div>
        """,
        unsafe_allow_html=True
    )


import streamlit as st

from components.sidebar import show_sidebar
from components.navbar import show_navbar
from components.metrics import show_metric_cards
from database import db

from components.cards import show_quick_actions
from components.cards import show_recent_activity
from components.charts import show_user_distribution
from components.student_form import show_student_form
from components.student_directory import show_student_directory


def show_super_admin_dashboard():

    show_sidebar()
    show_navbar()

    # Show registration success message after rerun
    if "student_created_message" in st.session_state:
        st.success(st.session_state.pop("student_created_message"))

    st.divider()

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

    show_metric_cards(
        students,
        managers,
        coordinators,
        admins
    )

    st.divider()

    # Quick Actions
    show_quick_actions()

    st.divider()

    show_recent_activity()

    # Student Directory
    show_student_directory()
    st.divider()

    # Show Student Form only after clicking Add Student
    if st.session_state.get("show_student_form", False):

        st.divider()

        show_student_form()

    st.divider()

    show_user_distribution(
        students,
        managers,
        coordinators,
        admins
    )

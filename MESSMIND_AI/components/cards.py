
import streamlit as st


def show_quick_actions():

    st.markdown(
        """
        <div style="
            color: #F39A55;
            font-size: 23px;
            font-weight: 850;
            margin-bottom: 5px;
        ">
            ⚡ Quick Actions
        </div>

        <div style="
            color: #E0EAE6;
            font-size: 13px;
            margin-bottom: 18px;
        ">
            Frequently used administration actions.
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "➕ Add Student",
            use_container_width=True
        ):
            st.session_state["show_student_form"] = True
            st.session_state["show_manager_form"] = False

        if st.button(
            "➕ Add Coordinator",
            use_container_width=True
        ):
            st.info(
                "Coordinator accounts are currently managed "
                "through the Manager dashboard."
            )

    with col2:

        if st.button(
            "👨‍💼 Add Manager",
            use_container_width=True
        ):
            st.session_state["show_manager_form"] = True
            st.session_state["show_student_form"] = False

        if st.button(
            "📊 View Reports",
            use_container_width=True
        ):
            st.info("Reports Module will be added in a later phase.")


def show_recent_activity():

    activities = [
        "👑 Super Admin logged in",
        "🎓 Student module initialized",
        "👨‍💼 Manager module ready",
        "📊 Dashboard loaded successfully",
    ]

    for activity in activities:

        st.markdown(
            f"""
            <div style="
                background: rgba(25, 65, 59, 0.85);
                border-left: 4px solid #E87524;
                border-radius: 9px;
                padding: 12px 15px;
                margin: 9px 0;
                color: #FFFFFF;
                font-size: 14px;
                font-weight: 600;
            ">
                {activity}
            </div>
            """,
            unsafe_allow_html=True
        )

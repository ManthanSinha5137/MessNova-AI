
import streamlit as st
from html import escape

from database import db
from services.session_service import session


ANNOUNCEMENT_TYPES = [
    "New Food Item",
    "Menu Change",
    "Special Meal"
]


def show_coordinator_announcements(
    college_id,
    mess_id,
    coordinator_id
):
    """Coordinator announcements for assigned Mess only."""

    user = session.get_session()

    if (
        not user
        or user.get("role") != "Coordinator"
        or str(user.get("id")) != str(coordinator_id)
    ):
        st.error("Unauthorized access.")
        return

    # -------------------------
    # VERIFY COORDINATOR
    # -------------------------

    coordinator = db.fetchone(
        """
        SELECT id
        FROM users
        WHERE id = ?
          AND role = 'Coordinator'
          AND college_id = ?
          AND mess_id = ?
          AND is_active = 1
        """,
        (coordinator_id, college_id, mess_id)
    )

    if not coordinator:
        st.error("Coordinator assignment could not be verified.")
        return

    # -------------------------
    # PREMIUM PURPLE UI
    # -------------------------

    st.markdown(
        """
        <style>

        .announcement-heading {
            color: #FFFFFF !important;
            font-size: 14px;
            font-weight: 800;
            letter-spacing: 1px;
        }

        .announcement-card {
            background: linear-gradient(
                145deg,
                rgba(85, 54, 135, 0.20),
                rgba(28, 20, 45, 0.90)
            );
            border: 1px solid rgba(168, 119, 255, 0.25);
            border-radius: 15px;
            padding: 17px;
            margin: 8px 0;
            color: #FFFFFF !important;
        }

        .announcement-card h4 {
            color: #FFFFFF !important;
            margin-bottom: 8px;
        }

        .announcement-card p {
            color: #FFFFFF !important;
            margin-bottom: 5px;
        }

        /* FORM LABELS */

        [data-testid="stForm"] label,
        [data-testid="stForm"] label p,
        [data-testid="stForm"] label span {
            color: #FFFFFF !important;
            font-weight: 750 !important;
        }

        /* INPUT BOXES */

        [data-testid="stForm"] input,
        [data-testid="stForm"] textarea,
        [data-testid="stForm"] [data-baseweb="select"] > div {
            background-color: #080808 !important;
            color: #FFFFFF !important;
            border: 1px solid #8B5CF6 !important;
            border-radius: 9px !important;
        }

        /* TYPED TEXT */

        [data-testid="stForm"] input,
        [data-testid="stForm"] textarea {
            -webkit-text-fill-color: #FFFFFF !important;
            caret-color: #FFFFFF !important;
        }

        /* PLACEHOLDER */

        [data-testid="stForm"] input::placeholder,
        [data-testid="stForm"] textarea::placeholder {
            color: #BDBDBD !important;
            -webkit-text-fill-color: #BDBDBD !important;
        }

        /* SELECTBOX TEXT */

        [data-testid="stForm"] [data-baseweb="select"] * {
            color: #FFFFFF !important;
        }

        /* SELECTBOX DROPDOWN */

        [data-baseweb="popover"] [role="option"] {
            color: #FFFFFF !important;
            background-color: #171027 !important;
        }

        [data-baseweb="popover"] [role="option"]:hover {
            background-color: #54269B !important;
        }

        /* PUBLISH BUTTON */

        [data-testid="stForm"] button {
            background: #080808 !important;
            color: #FFFFFF !important;
            border: 1px solid #9858E8 !important;
            border-radius: 10px !important;
            font-weight: 800 !important;
        }

        [data-testid="stForm"] button:hover {
            background: #25143D !important;
            color: #FFFFFF !important;
            border-color: #C5A4FF !important;
        }

        /* HISTORY BUTTON */

        [data-testid="stVerticalBlock"] button {
            border-radius: 9px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    # -------------------------
    # ANNOUNCEMENT SECTION
    # -------------------------

    st.subheader("📢 Food Announcements")

    st.caption(
        "Publish food updates for students of your assigned Mess."
    )

    # -------------------------
    # CREATE ANNOUNCEMENT
    # -------------------------

    with st.container(border=True):

        st.markdown("#### ✍️ Create Announcement")

        with st.form("coordinator_announcement_form"):

            announcement_type = st.selectbox(
                "Announcement Type",
                ANNOUNCEMENT_TYPES
            )

            title = st.text_input(
                "Announcement Title",
                placeholder="Example: Special Dinner Today"
            )

            message = st.text_area(
                "Announcement Details",
                placeholder="Enter announcement details...",
                height=110
            )

            publish = st.form_submit_button(
                "📢 Publish Announcement",
                use_container_width=True
            )

            if publish:

                clean_title = title.strip()
                clean_message = message.strip()

                if not clean_title or not clean_message:
                    st.error(
                        "Please enter both title and announcement details."
                    )

                else:
                    db.execute(
                        """
                        INSERT INTO food_announcements (
                            college_id,
                            mess_id,
                            announcement_type,
                            title,
                            message,
                            created_by,
                            is_active
                        )
                        VALUES (?, ?, ?, ?, ?, ?, 1)
                        """,
                        (
                            college_id,
                            mess_id,
                            announcement_type,
                            clean_title,
                            clean_message,
                            coordinator_id
                        )
                    )

                    st.success(
                        "Announcement published successfully!"
                    )

                    st.rerun()

    st.divider()

    # -------------------------
    # ANNOUNCEMENT HISTORY
    # -------------------------

    st.markdown("#### 📋 Announcement History")

    announcements = db.fetchall(
        """
        SELECT
            id,
            announcement_type,
            title,
            message,
            is_active,
            created_at
        FROM food_announcements
        WHERE college_id = ?
          AND mess_id = ?
        ORDER BY created_at DESC, id DESC
        """,
        (college_id, mess_id)
    )

    if not announcements:
        st.info("No announcements have been created yet.")
        return

    # -------------------------
    # DISPLAY ANNOUNCEMENTS
    # -------------------------

    for item in announcements:

        (
            announcement_id,
            announcement_type,
            announcement_title,
            announcement_message,
            is_active,
            created_at
        ) = item

        with st.container(border=True):

            left, right = st.columns([4, 1])

            with left:

                status = (
                    "🟢 Published"
                    if is_active
                    else "⚪ Inactive"
                )

                st.markdown(
                    f"**{escape(str(announcement_title))}**"
                )

                st.caption(
                    f"{escape(str(announcement_type))} • "
                    f"{status} • "
                    f"{escape(str(created_at or ''))}"
                )

                st.write(str(announcement_message))

            with right:

                if is_active:

                    if st.button(
                        "Deactivate",
                        key=f"deactivate_announcement_{announcement_id}",
                        use_container_width=True
                    ):

                        db.execute(
                            """
                            UPDATE food_announcements
                            SET is_active = 0
                            WHERE id = ?
                              AND college_id = ?
                              AND mess_id = ?
                            """,
                            (
                                announcement_id,
                                college_id,
                                mess_id
                            )
                        )

                        st.success("Announcement deactivated.")
                        st.rerun()

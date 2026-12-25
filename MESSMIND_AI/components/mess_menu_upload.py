
import streamlit as st
from pathlib import Path
from datetime import date
from uuid import uuid4

from database import db
from services.session_service import session


UPLOAD_DIR = Path("assets/uploads/mess_menus")
MAX_FILE_SIZE = 10 * 1024 * 1024


def show_mess_menu_upload(college_id, mess_id, coordinator_id):

    # ====================================
    # AUTHENTICATION
    # ====================================

    user = session.get_session()

    if not user or user.get("role") != "Coordinator":
        st.error("Only Coordinators can upload and publish mess menus.")
        return

    if (
        str(user.get("id")) != str(coordinator_id)
        or str(user.get("college_id")) != str(college_id)
        or str(user.get("mess_id")) != str(mess_id)
    ):
        st.error("You are not authorized to manage this Mess menu.")
        return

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

    # ====================================
    # PREMIUM UI
    # ====================================

    st.markdown("""
        <style>

        .menu-heading {
            color: #FFFFFF;
            font-size: 27px;
            font-weight: 850;
            margin-bottom: 5px;
        }

        .menu-subheading {
            color: #BCA8E5;
            font-size: 13px;
            margin-bottom: 22px;
        }

        div[data-testid="stFileUploader"] {
            background: #FFFFFF !important;
            border: 1px dashed #8055BD !important;
            border-radius: 14px;
            padding: 14px;
        }

        /* Upload labels and instructions */

        div[data-testid="stFileUploader"] label,
        div[data-testid="stFileUploader"] span,
        div[data-testid="stFileUploader"] small,
        div[data-testid="stFileUploader"] p {
            color: #111111 !important;
            font-weight: 650 !important;
        }

        /* Browse Files button */

        div[data-testid="stFileUploader"] button {
            background: #171027 !important;
            color: #FFFFFF !important;
            border: 1px solid #8055BD !important;
            border-radius: 9px;
        }

        div[data-testid="stFileUploader"] button p,
        div[data-testid="stFileUploader"] button span {
            color: #FFFFFF !important;
        }

        /* Date fields */

        div[data-testid="stDateInput"] label {
            color: #FFFFFF !important;
            font-weight: 650;
        }

        div[data-testid="stDateInput"] input {
            color: #171027 !important;
            background: #FFFFFF !important;
        }

        /* Preview and Download buttons */

        div[data-testid="stDownloadButton"] button {
            background: #FFFFFF !important;
            color: #111111 !important;
            border: 1px solid #BCA8E5 !important;
            border-radius: 10px;
            font-weight: 750 !important;
        }

        div[data-testid="stDownloadButton"] button p,
        div[data-testid="stDownloadButton"] button span {
            color: #111111 !important;
        }

        div[data-testid="stDownloadButton"] button:hover {
            background: #F0EAF8 !important;
            color: #000000 !important;
            border-color: #8055BD !important;
        }

        /* PDF History */

        div[data-testid="stVerticalBlockBorderWrapper"] {
            color: #FFFFFF;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] strong {
            color: #FFFFFF !important;
            font-size: 15px !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] small {
            color: #D5C6EF !important;
            font-size: 13px !important;
        }

        </style>
    """, unsafe_allow_html=True)

    # ====================================
    # HEADER
    # ====================================

    st.markdown(
        '<div class="menu-heading">📅 Mess Menu & Meal Plan</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="menu-subheading">'
        'Upload your monthly or weekly mess menu PDF and publish it for students.'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    # ====================================
    # PDF UPLOAD
    # ====================================

    st.markdown("### 📤 Upload Menu PDF")

    uploaded_file = st.file_uploader(
        "Choose monthly / weekly menu PDF",
        type=["pdf"],
        accept_multiple_files=False,
        help="PDF only. Maximum size 10 MB.",
        key="mess_menu_pdf_uploader"
    )

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            "Menu Start Date",
            value=date.today(),
            key="menu_start_date"
        )

    with col2:
        end_date = st.date_input(
            "Menu End Date",
            value=date.today(),
            key="menu_end_date"
        )

    valid_pdf = False

    if uploaded_file:

        file_bytes = uploaded_file.getvalue()

        if len(file_bytes) > MAX_FILE_SIZE:
            st.error("PDF size must not exceed 10 MB.")

        elif not file_bytes.startswith(b"%PDF"):
            st.error("Invalid PDF. Please upload a valid PDF document.")

        else:
            valid_pdf = True

            st.success(
                f"PDF selected successfully: {uploaded_file.name}"
            )

            st.markdown("#### 👁️ PDF Preview")

            st.download_button(
                label="⬇️ Preview / Download Selected PDF",
                data=file_bytes,
                file_name=uploaded_file.name,
                mime="application/pdf",
                key="preview_selected_menu",
                use_container_width=True
            )

    if end_date < start_date:
        st.error("End Date cannot be earlier than Start Date.")

    st.divider()

    # ====================================
    # DRAFT AND PUBLISH
    # ====================================

    if valid_pdf and end_date >= start_date:

        st.markdown("### 🚀 Menu Publishing")

        draft_col, publish_col = st.columns(2)

        with draft_col:
            save_draft = st.button(
                "💾 Save as Draft",
                use_container_width=True
            )

        with publish_col:
            publish_menu = st.button(
                "🚀 Publish Menu",
                type="primary",
                use_container_width=True
            )

        if save_draft:

            _save_menu_document(
                uploaded_file,
                college_id,
                mess_id,
                coordinator_id,
                start_date,
                end_date,
                "Draft"
            )

        if publish_menu:
            st.session_state["confirm_menu_publish"] = True

        if st.session_state.get("confirm_menu_publish", False):

            st.warning(
                "Confirm publishing this menu? "
                "Students will be able to access the published PDF."
            )

            confirm_col, cancel_col = st.columns(2)

            with confirm_col:

                if st.button(
                    "Yes, Confirm Publish",
                    type="primary",
                    use_container_width=True
                ):

                    success = _save_menu_document(
                        uploaded_file,
                        college_id,
                        mess_id,
                        coordinator_id,
                        start_date,
                        end_date,
                        "Published"
                    )

                    if success:
                        st.session_state["confirm_menu_publish"] = False
                        st.rerun()

            with cancel_col:

                if st.button(
                    "Cancel",
                    use_container_width=True
                ):

                    st.session_state["confirm_menu_publish"] = False
                    st.rerun()

    else:
        st.info(
            "Upload a valid PDF and select a valid date range to continue."
        )

    # ====================================
    # PDF HISTORY
    # ====================================

    st.divider()
    st.markdown("### 📂 Menu Document History")

    documents = db.fetchall(
        """
        SELECT
            id,
            file_name,
            file_path,
            start_date,
            end_date,
            status,
            created_at,
            published_at
        FROM mess_menu_documents
        WHERE college_id = ?
          AND mess_id = ?
        ORDER BY created_at DESC
        """,
        (college_id, mess_id)
    )

    if not documents:
        st.info("No menu documents uploaded yet.")
        return

    for document in documents:

        (
            document_id,
            file_name,
            file_path,
            doc_start,
            doc_end,
            status,
            created_at,
            published_at
        ) = document

        with st.container(border=True):

            left, right = st.columns([3, 1])

            with left:

                st.markdown(f"**📄 {file_name}**")

                st.caption(
                    f"Menu Period: {doc_start} to {doc_end}"
                )

                st.caption(
                    f"Uploaded: {created_at}"
                )

                if published_at:
                    st.caption(
                        f"Published: {published_at}"
                    )

            with right:

                if status == "Published":
                    st.success("Published")

                elif status == "Archived":
                    st.info("Archived")

                else:
                    st.warning("Draft")

            saved_path = Path(file_path)

            if saved_path.is_file():

                try:

                    pdf_data = saved_path.read_bytes()

                    st.download_button(
                        "⬇️ Download PDF",
                        data=pdf_data,
                        file_name=file_name,
                        mime="application/pdf",
                        key=f"download_menu_{document_id}"
                    )

                except OSError:
                    st.error("Unable to read this PDF.")

            else:
                st.error("PDF file is missing from storage.")


# ====================================
# SAVE MENU DOCUMENT
# ====================================

def _save_menu_document(
    uploaded_file,
    college_id,
    mess_id,
    coordinator_id,
    start_date,
    end_date,
    status
):

    file_path = None

    try:

        # Revalidate Coordinator session

        user = session.get_session()

        if (
            not user
            or user.get("role") != "Coordinator"
            or str(user.get("id")) != str(coordinator_id)
            or str(user.get("college_id")) != str(college_id)
            or str(user.get("mess_id")) != str(mess_id)
        ):
            st.error(
                "Session expired or Coordinator authorization failed."
            )
            return False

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
            return False

        if status not in ("Draft", "Published"):
            st.error("Invalid menu status.")
            return False

        file_bytes = uploaded_file.getvalue()

        if len(file_bytes) > MAX_FILE_SIZE:
            st.error("PDF size exceeds the 10 MB limit.")
            return False

        if not file_bytes.startswith(b"%PDF"):
            st.error("Invalid PDF file.")
            return False

        if end_date < start_date:
            st.error("Invalid menu date range.")
            return False

        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

        original_name = Path(uploaded_file.name).name

        safe_stem = "".join(
            char for char in Path(original_name).stem
            if char.isalnum() or char in ("-", "_")
        )[:60] or "mess_menu"

        stored_name = f"{safe_stem}_{uuid4().hex}.pdf"

        file_path = UPLOAD_DIR / stored_name

        file_path.write_bytes(file_bytes)

        if status == "Published":

            db.execute(
                """
                UPDATE mess_menu_documents
                SET status = 'Archived'
                WHERE college_id = ?
                  AND mess_id = ?
                  AND status = 'Published'
                """,
                (college_id, mess_id)
            )

        db.execute(
            """
            INSERT INTO mess_menu_documents (
                college_id,
                mess_id,
                file_name,
                file_path,
                start_date,
                end_date,
                uploaded_by,
                status,
                published_at
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?,
                CASE
                    WHEN ? = 'Published'
                    THEN CURRENT_TIMESTAMP
                    ELSE NULL
                END
            )
            """,
            (
                college_id,
                mess_id,
                original_name,
                str(file_path),
                start_date.isoformat(),
                end_date.isoformat(),
                coordinator_id,
                status,
                status
            )
        )

        if status == "Published":
            st.success("Menu published successfully!")
        else:
            st.success("Menu saved as Draft successfully!")

        return True

    except Exception as error:

        if file_path and file_path.exists():
            try:
                file_path.unlink()
            except OSError:
                pass

        st.error(f"Unable to save menu: {error}")
        return False

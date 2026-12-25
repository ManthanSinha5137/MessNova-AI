
import streamlit as st
import pandas as pd


def show_user_distribution(students, managers, coordinators, admins):

    data = pd.DataFrame(
        {
            "Role": [
                "Students",
                "Managers",
                "Coordinators",
                "Super Admin"
            ],
            "Users": [
                students,
                managers,
                coordinators,
                admins
            ]
        }
    )

    st.markdown("""
        <style>
        /* Chart labels and text visibility */
        [data-testid="stVegaLiteChart"] text {
            fill: #FFFFFF !important;
        }

        /* Chart container */
        [data-testid="stVegaLiteChart"] {
            background: transparent !important;
        }
        </style>
    """, unsafe_allow_html=True)

    st.bar_chart(
        data.set_index("Role"),
        color="#F39A55",
        height=320
    )

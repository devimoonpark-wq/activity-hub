
import streamlit as st
from database import initialize_database

st.set_page_config(
    page_title="Activity Hub V3",
    page_icon="📊",
    layout="wide"
)

initialize_database()

# Sidebar navigation
with st.sidebar:
    st.title("Activity Hub")
    st.caption("Personal Work Management")
    st.divider()

    year = st.selectbox(
        "Reporting Year",
        [2025, 2026, 2027, 2028],
        index=1
    )

    page = st.radio(
        "Workspace",
        [
            "Overview",
            "Goals & KPI",
            "University Partnership",
            "Belajar Digital",
            "Digital Performance",
            "Internal Program",
            "Activities",
            "Import Data",
            "Export & Backup"
        ]
    )

    st.divider()
    st.caption("Version 3.0 — Development")

# Overview
if page == "Overview":
    st.title("Activity Hub")
    st.caption(f"Work Management Overview | {year}")

    st.info(
        "Welcome to Activity Hub V3. "
        "Your personal work management system."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Annual Goals", "—")
    col2.metric("Universities", "—")
    col3.metric("Course Batches", "—")
    col4.metric("Internal Programs", "—")

    st.divider()

    st.subheader("Work Areas")

    left, right = st.columns(2)

    with left:
        st.markdown("### University Partnership")
        st.caption("Relationships, notes and collaborations")

        st.markdown("### Belajar Digital")
        st.caption("Course planning and performance")

        st.markdown("### Goals & KPI")
        st.caption("Annual objectives and milestones")

    with right:
        st.markdown("### Digital Performance")
        st.caption("SEO and social media performance")

        st.markdown("### Internal Program")
        st.caption("Program planning and outcomes")

# Goals & KPI
elif page == "Goals & KPI":
    st.title("Goals & KPI")
    st.caption(f"Annual objectives and progress | {year}")
    st.info("Goal management will be available here.")

# University Partnership
elif page == "University Partnership":
    st.title("University Partnership")
    st.caption("University relationships and collaboration history")

    tab1, tab2, tab3 = st.tabs(
        ["Universities", "Collaborations", "Follow-ups"]
    )

    with tab1:
        st.info("University directory")

    with tab2:
        st.info("Collaboration records")

    with tab3:
        st.info("Upcoming follow-ups")

# Belajar Digital
elif page == "Belajar Digital":
    st.title("Belajar Digital")
    st.caption(f"Course management and performance | {year}")

    tab1, tab2, tab3 = st.tabs(
        ["Course Batches", "Acquisition", "Performance"]
    )

    with tab1:
        st.info("Course batch records")

    with tab2:
        st.info("Participant acquisition")

    with tab3:
        st.info("Course results and conversion")

# Digital Performance
elif page == "Digital Performance":
    st.title("Digital Performance")
    st.caption(f"Digital visibility and performance | {year}")

    tab1, tab2, tab3 = st.tabs(
        ["SEO", "Social Media", "Glassdoor"]
    )

    with tab1:
        st.info("Google Search Console performance")

    with tab2:
        st.info("Monthly social media performance")

    with tab3:
        st.info("Employer branding performance")

# Internal Program
elif page == "Internal Program":
    st.title("Internal Program")
    st.caption(f"Program planning and evaluation | {year}")

    tab1, tab2 = st.tabs(
        ["Program Calendar", "Program History"]
    )

    with tab1:
        st.info("Upcoming and planned programs")

    with tab2:
        st.info("Completed programs and outcomes")

# Activities
elif page == "Activities":
    st.title("Activities")
    st.caption(f"Historical activity records | {year}")
    st.info("Connected activity history")

# Import Data
elif page == "Import Data":
    st.title("Import Data")
    st.caption("Import CSV and Excel records")
    st.info("Data import and validation will be developed here.")

# Export & Backup
elif page == "Export & Backup":
    st.title("Export & Backup")
    st.caption("Data management and recovery")
    st.info("Export and backup functions will be developed here.")

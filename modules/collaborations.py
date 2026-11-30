
import streamlit as st
import pandas as pd

from datetime import date
from database import get_connection


METRICS = [
    "Participants",
    "Belajar Digital Interest",
    "Course Registrations",
    "CVs Collected",
    "Interview Invitations",
    "Interview Attendance",
    "Potential to Hire",
    "Actual Hires"
]

TYPES = [
    "Seminar",
    "Workshop",
    "Job Fair",
    "Guest Lecture",
    "Job Promotion",
    "MoU / MoA",
    "Other"
]

STATUSES = [
    "Planning",
    "Pending",
    "Confirmed",
    "Completed",
    "Cancelled"
]


def read_data(query, parameters=()):
    connection = get_connection()

    try:
        return pd.read_sql_query(
            query, connection, params=parameters
        )
    finally:
        connection.close()


def save_data(query, parameters=()):
    connection = get_connection()

    try:
        connection.execute(query, parameters)
        connection.commit()
    finally:
        connection.close()


def parse_date(value):
    if pd.isna(value) or not value:
        return None

    return date.fromisoformat(value)


def render(year):

    st.subheader("Collaboration Records")

    universities = read_data("""
        SELECT university_id, name
        FROM universities
        ORDER BY name
    """)

    if universities.empty:
        st.info("Add a university first.")
        return

    university_options = dict(zip(
        universities["university_id"],
        universities["name"]
    ))

    # ADD COLLABORATION

    with st.expander("Add Collaboration"):

        with st.form("new_collaboration"):

            university_id = st.selectbox(
                "University",
                list(university_options),
                format_func=lambda uid:
                    university_options[uid]
            )

            name = st.text_input("Collaboration Name")

            collaboration_type = st.selectbox(
                "Type", TYPES
            )

            col1, col2 = st.columns(2)

            planned_date = col1.date_input(
                "Planned Date", value=None
            )

            actual_date = col2.date_input(
                "Actual Date", value=None
            )

            status = st.selectbox(
                "Status", STATUSES
            )

            objective = st.text_area(
                "Objective (Optional)"
            )

            outcome = st.text_area(
                "Outcome (Optional)"
            )

            if st.form_submit_button("Save Collaboration"):

                if not name.strip():
                    st.error("Name is required.")

                elif status == "Completed" and not actual_date:
                    st.error(
                        "Enter the actual completion date."
                    )

                else:
                    save_data("""
                        INSERT INTO collaborations
                        (university_id, name,
                         collaboration_type, planned_date,
                         actual_date, status,
                         objective, outcome)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        int(university_id),
                        name.strip(),
                        collaboration_type,
                        planned_date.isoformat()
                        if planned_date else None,
                        actual_date.isoformat()
                        if actual_date else None,
                        status,
                        objective.strip(),
                        outcome.strip()
                    ))

                    st.rerun()

    # COLLABORATION DIRECTORY

    records = read_data("""
        SELECT c.*, u.name AS university
        FROM collaborations c
        JOIN universities u
            ON c.university_id = u.university_id
        ORDER BY COALESCE(
            c.actual_date, c.planned_date
        ) DESC
    """)

    if records.empty:
        st.info("No collaborations yet.")
        return

    show_all = st.checkbox(
        "Show all years and undated records",
        value=True
    )

    if not show_all:

        reporting_date = records["actual_date"].fillna(
            records["planned_date"]
        ).fillna("")

        records = records[
            reporting_date.str.startswith(str(year))
        ]

    if records.empty:
        st.info("No collaborations for this year.")
        return

    st.dataframe(
        records[[
            "university",
            "name",
            "collaboration_type",
            "planned_date",
            "actual_date",
            "status"
        ]],
        hide_index=True,
        use_container_width=True
    )

    collaboration_options = {
        int(row["collaboration_id"]):
            f"{row['university']} — {row['name']}"
        for _, row in records.iterrows()
    }

    collaboration_id = st.selectbox(
        "Open Collaboration",
        list(collaboration_options),
        format_func=lambda cid:
            collaboration_options[cid]
    )

    profile = records[
        records["collaboration_id"] == collaboration_id
    ].iloc[0]

    st.divider()
    st.subheader(profile["name"])
    st.caption(
        f"{profile['university']} | {profile['status']}"
    )

    details_tab, kpi_tab, history_tab = st.tabs([
        "Details",
        "KPI Results",
        "Communication"
    ])

    # EDIT COLLABORATION

    with details_tab:

        with st.form(f"edit_collaboration_{collaboration_id}"):

            edit_name = st.text_input(
                "Collaboration Name",
                value=profile["name"]
            )

            edit_type = st.selectbox(
                "Type",
                TYPES,
                index=TYPES.index(
                    profile["collaboration_type"]
                )
            )

            edit_planned = st.date_input(
                "Planned Date",
                value=parse_date(profile["planned_date"])
            )

            edit_actual = st.date_input(
                "Actual Date",
                value=parse_date(profile["actual_date"])
            )

            edit_status = st.selectbox(
                "Status",
                STATUSES,
                index=STATUSES.index(profile["status"])
            )

            edit_objective = st.text_area(
                "Objective (Optional)",
                value=profile["objective"] or ""
            )

            edit_outcome = st.text_area(
                "Outcome (Optional)",
                value=profile["outcome"] or ""
            )

            if st.form_submit_button("Update Collaboration"):

                if not edit_name.strip():
                    st.error("Name is required.")

                elif edit_status == "Completed" and not edit_actual:
                    st.error("Actual date is required.")

                else:
                    save_data("""
                        UPDATE collaborations
                        SET name = ?,
                            collaboration_type = ?,
                            planned_date = ?,
                            actual_date = ?,
                            status = ?,
                            objective = ?,
                            outcome = ?
                        WHERE collaboration_id = ?
                    """, (
                        edit_name.strip(),
                        edit_type,
                        edit_planned.isoformat()
                        if edit_planned else None,
                        edit_actual.isoformat()
                        if edit_actual else None,
                        edit_status,
                        edit_objective.strip(),
                        edit_outcome.strip(),
                        int(collaboration_id)
                    ))

                    st.rerun()

    # KPI RESULTS

    with kpi_tab:

        results = read_data("""
            SELECT metric, value, unit,
                   data_source, notes
            FROM kpi_records
            WHERE collaboration_id = ?
            ORDER BY metric
        """, (int(collaboration_id),))

        if results.empty:
            st.info("No KPI results recorded yet.")

        else:

            for start in range(0, len(results), 3):

                columns = st.columns(3)

                for col, (_, result) in zip(
                    columns,
                    results.iloc[start:start + 3].iterrows()
                ):
                    col.metric(
                        result["metric"],
                        int(result["value"])
                    )

            st.dataframe(
                results,
                hide_index=True,
                use_container_width=True
            )

        values = dict(zip(
            results["metric"],
            results["value"]
        ))

        participants = values.get("Participants")
        interest = values.get("Belajar Digital Interest")

        if participants is not None and participants > 0:
            if interest is not None:
                st.metric(
                    "Participant-to-Interest Rate",
                    f"{interest / participants * 100:.1f}%"
                )

        st.divider()
        st.subheader("Add or Update KPI Result")

        metric = st.selectbox(
            "Metric",
            METRICS,
            key=f"metric_{collaboration_id}"
        )

        existing = results[results["metric"] == metric]

        old_value = (
            int(existing.iloc[0]["value"])
            if not existing.empty else None
        )

        old_source = (
            existing.iloc[0]["data_source"] or ""
            if not existing.empty else ""
        )

        old_notes = (
            existing.iloc[0]["notes"] or ""
            if not existing.empty else ""
        )

        with st.form(
            f"kpi_{collaboration_id}_{metric}"
        ):

            value = st.number_input(
                "Actual Result",
                min_value=0,
                step=1,
                value=old_value
            )

            source = st.text_input(
                "Data Source (Optional)",
                value=old_source
            )

            notes = st.text_area(
                "Notes (Optional)",
                value=old_notes
            )

            if st.form_submit_button("Save KPI Result"):

                if value is None:
                    st.error("Enter a result first.")

                else:
                    save_data("""
                        INSERT INTO kpi_records
                        (collaboration_id, metric,
                         value, data_source, notes)
                        VALUES (?, ?, ?, ?, ?)

                        ON CONFLICT (
                            collaboration_id, metric
                        )
                        DO UPDATE SET
                            value = excluded.value,
                            data_source = excluded.data_source,
                            notes = excluded.notes,
                            updated_at = CURRENT_TIMESTAMP
                    """, (
                        int(collaboration_id),
                        metric,
                        int(value),
                        source.strip(),
                        notes.strip()
                    ))

                    st.rerun()

    # LINKED COMMUNICATION HISTORY

    with history_tab:

        notes = read_data("""
            SELECT *
            FROM university_notes
            WHERE collaboration_id = ?
            ORDER BY note_date DESC, note_id DESC
        """, (int(collaboration_id),))

        if notes.empty:
            st.info("No linked communication notes.")

        for _, note in notes.iterrows():

            with st.container(border=True):

                st.caption(
                    f"{note['note_date']} | "
                    f"{note['communication_type']}"
                )

                st.subheader(note["subject"])
                st.write(note["note"])

                if note["next_action"]:
                    st.write(
                        "Next action:",
                        note["next_action"]
                    )

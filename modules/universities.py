from modules import collaborations as collaboration_module
import streamlit as st
import pandas as pd
import sqlite3

from datetime import date
from database import get_connection


# Database helper functions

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


def render(year):

    st.title("University Partnership")
    st.caption(
        "Manage university relationships, "
        "communication history and collaborations"
    )

    universities = read_data("""
        SELECT * FROM universities
        ORDER BY name
    """)

    collaborations = read_data("""
        SELECT * FROM collaborations
    """)

    follow_ups = read_data("""
        SELECT
            n.note_id,
            u.name AS university,
            n.next_action,
            n.follow_up_date
        FROM university_notes n
        JOIN universities u
            ON n.university_id = u.university_id
        WHERE n.follow_up_status = 'Open'
            AND n.follow_up_date IS NOT NULL
        ORDER BY n.follow_up_date
    """)

    col1, col2, col3 = st.columns(3)

    col1.metric("Universities", len(universities))
    col2.metric("Collaborations", len(collaborations))
    col3.metric("Open Follow-ups", len(follow_ups))

    tab1, tab2, tab3 = st.tabs([
        "Universities",
        "Collaborations",
        "Follow-ups"
    ])

    # UNIVERSITY DIRECTORY

    with tab1:

        with st.expander("Add University"):

            with st.form("add_university"):

                name = st.text_input("University Name")
                location = st.text_input("Location")
                contact = st.text_input("Contact / PIC")
                department = st.text_input("Department")

                status = st.selectbox(
                    "Relationship Status",
                    ["Developing", "Active",
                     "Dormant", "Closed"]
                )

                objective = st.text_area(
                    "Partnership Objective"
                )

                submitted = st.form_submit_button(
                    "Save University"
                )

                if submitted:

                    if not name.strip():
                        st.error(
                            "University name is required."
                        )

                    else:
                        try:
                            save_data("""
                                INSERT INTO universities
                                (name, location, contact,
                                 department, status, objective)
                                VALUES (?, ?, ?, ?, ?, ?)
                            """, (
                                name.strip(),
                                location.strip(),
                                contact.strip(),
                                department.strip(),
                                status,
                                objective.strip()
                            ))

                            st.rerun()

                        except sqlite3.IntegrityError:
                            st.error(
                                "University already exists."
                            )

        if universities.empty:
            st.info("No university records yet.")

        else:

            search = st.text_input(
                "Search University"
            )

            filtered = universities[
                universities["name"].str.contains(
                    search,
                    case=False,
                    regex=False
                )
            ]

            st.dataframe(
                filtered[
                    ["name", "location",
                     "contact", "status"]
                ],
                hide_index=True,
                use_container_width=True
            )

            st.divider()

            university_id = st.selectbox(
                "Open University Profile",
                universities["university_id"].tolist(),
                format_func=lambda uid: universities.loc[
                    universities["university_id"] == uid,
                    "name"
                ].iloc[0]
            )

            profile = universities[
                universities["university_id"]
                == university_id
            ].iloc[0]

            st.subheader(profile["name"])
            st.write("Location:", profile["location"])
            st.write("Contact:", profile["contact"])
            st.write("Department:", profile["department"])
            st.write("Status:", profile["status"])
            st.write("Objective:", profile["objective"])

            # EDIT UNIVERSITY

            with st.expander("Edit University Profile"):

                with st.form(
                    f"edit_university_{university_id}"
                ):

                    edit_name = st.text_input(
                        "University Name",
                        value=profile["name"]
                    )

                    edit_location = st.text_input(
                        "Location",
                        value=profile["location"] or ""
                    )

                    edit_contact = st.text_input(
                        "Contact / PIC",
                        value=profile["contact"] or ""
                    )

                    edit_department = st.text_input(
                        "Department",
                        value=profile["department"] or ""
                    )

                    statuses = [
                        "Developing", "Active",
                        "Dormant", "Closed"
                    ]

                    edit_status = st.selectbox(
                        "Status",
                        statuses,
                        index=statuses.index(
                            profile["status"]
                        )
                    )

                    edit_objective = st.text_area(
                        "Objective",
                        value=profile["objective"] or ""
                    )

                    if st.form_submit_button(
                        "Update Profile"
                    ):

                        if not edit_name.strip():
                            st.error("Name is required.")

                        else:
                            try:
                                save_data("""
                                    UPDATE universities
                                    SET name = ?,
                                        location = ?,
                                        contact = ?,
                                        department = ?,
                                        status = ?,
                                        objective = ?
                                    WHERE university_id = ?
                                """, (
                                    edit_name.strip(),
                                    edit_location.strip(),
                                    edit_contact.strip(),
                                    edit_department.strip(),
                                    edit_status,
                                    edit_objective.strip(),
                                    int(university_id)
                                ))

                                st.rerun()

                            except sqlite3.IntegrityError:
                                st.error(
                                    "University name "
                                    "already exists."
                                )

            # COMMUNICATION NOTES

            st.divider()
            st.subheader("Communication History")

            related_collaborations = read_data("""
                SELECT collaboration_id, name
                FROM collaborations
                WHERE university_id = ?
            """, (int(university_id),))

            collaboration_options = {
                0: "No linked collaboration"
            }

            collaboration_options.update(
                dict(zip(
                    related_collaborations[
                        "collaboration_id"
                    ],
                    related_collaborations["name"]
                ))
            )

            with st.expander("Add Communication Note"):

                with st.form(
                    f"add_note_{university_id}"
                ):

                    note_date = st.date_input(
                        "Date",
                        value=date.today()
                    )

                    note_contact = st.text_input(
                        "Contact",
                        value=profile["contact"] or ""
                    )

                    communication_type = st.selectbox(
                        "Communication Type",
                        ["WhatsApp", "Email", "Meeting",
                         "Phone Call", "Other"]
                    )

                    subject = st.text_input("Subject")
                    note = st.text_area("Note")
                    next_action = st.text_input(
                        "Next Action"
                    )

                    follow_up_date = st.date_input(
                        "Follow-up Date (Optional)",
                        value=None
                    )

                    linked_collaboration = st.selectbox(
                        "Linked Collaboration",
                        list(collaboration_options.keys()),
                        format_func=lambda cid:
                            collaboration_options[cid]
                    )

                    if st.form_submit_button("Save Note"):

                        if not subject.strip() or not note.strip():
                            st.error(
                                "Subject and note are required."
                            )

                        else:
                            save_data("""
                                INSERT INTO university_notes
                                (university_id, note_date,
                                 contact, communication_type,
                                 subject, note, next_action,
                                 follow_up_date,
                                 collaboration_id)
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """, (
                                int(university_id),
                                note_date.isoformat(),
                                note_contact.strip(),
                                communication_type,
                                subject.strip(),
                                note.strip(),
                                next_action.strip(),
                                follow_up_date.isoformat()
                                if follow_up_date else None,
                                int(linked_collaboration)
                                if linked_collaboration else None
                            ))

                            st.rerun()

            notes = read_data("""
                SELECT n.*, c.name AS collaboration_name
                FROM university_notes n
                LEFT JOIN collaborations c
                    ON n.collaboration_id =
                       c.collaboration_id
                WHERE n.university_id = ?
                ORDER BY n.note_date DESC,
                         n.note_id DESC
            """, (int(university_id),))

            if notes.empty:
                st.info("No communication notes yet.")

            for _, record in notes.iterrows():

                with st.container(border=True):

                    st.caption(
                        f"{record['note_date']} | "
                        f"{record['communication_type']} | "
                        f"{record['contact']}"
                    )

                    st.subheader(record["subject"])
                    st.write(record["note"])

                    with st.expander("Edit Communication Note"):

                        with st.form(
                            f"edit_note_{record['note_id']}"
                        ):

                            edited_date = st.date_input(
                                "Communication Date",
                                value=date.fromisoformat(
                                    record["note_date"]
                                )
                            )

                            edited_contact = st.text_input(
                                "Contact",
                                value=record["contact"] or ""
                            )

                            edited_subject = st.text_input(
                                "Subject",
                                value=record["subject"]
                            )

                            edited_note = st.text_area(
                                "Note",
                                value=record["note"]
                            )

                            edited_action = st.text_input(
                                "Next Action",
                                value=record["next_action"] or ""
                            )

                            edited_follow_up = st.date_input(
                                "Follow-up Date",
                                value=date.fromisoformat(
                                    record["follow_up_date"]
                                )
                                if record["follow_up_date"]
                                else None
                            )

                            options = list(
                                collaboration_options.keys()
                            )

                            current_link = (
                                int(record["collaboration_id"])
                                if pd.notna(
                                    record["collaboration_id"]
                                ) else 0
                            )

                            edited_link = st.selectbox(
                                "Linked Collaboration",
                                options,
                                index=options.index(current_link),
                                format_func=lambda cid:
                                    collaboration_options[cid]
                            )

                            edited_status = st.selectbox(
                                "Follow-up Status",
                                ["Open", "Completed"],
                                index=0 if record[
                                    "follow_up_status"
                                ] == "Open" else 1
                            )

                            if st.form_submit_button("Update Note"):

                                if not edited_subject.strip() or not edited_note.strip():
                                    st.error(
                                        "Subject and note are required."
                                    )

                                else:
                                    save_data("""
                                        UPDATE university_notes
                                        SET note_date = ?,
                                            contact = ?,
                                            subject = ?,
                                            note = ?,
                                            next_action = ?,
                                            follow_up_date = ?,
                                            collaboration_id = ?,
                                            follow_up_status = ?
                                        WHERE note_id = ?
                                    """, (
                                        edited_date.isoformat(),
                                        edited_contact.strip(),
                                        edited_subject.strip(),
                                        edited_note.strip(),
                                        edited_action.strip(),
                                        edited_follow_up.isoformat()
                                        if edited_follow_up else None,
                                        int(edited_link)
                                        if edited_link else None,
                                        edited_status,
                                        int(record["note_id"])
                                    ))

                                    st.rerun()


                    if record["next_action"]:
                        st.write(
                            "Next action:",
                            record["next_action"]
                        )

                    if record["follow_up_date"]:
                        st.caption(
                            f"Follow-up: "
                            f"{record['follow_up_date']} | "
                            f"{record['follow_up_status']}"
                        )

                    if pd.notna(
                        record["collaboration_name"]
                    ):
                        st.caption(
                            "Linked collaboration: "
                            + record["collaboration_name"]
                        )

    # COLLABORATIONS

    with tab2:
        collaboration_module.render(year)

    # FOLLOW-UPS

    with tab3:

        st.subheader("Open Follow-ups")

        if follow_ups.empty:
            st.info("No open dated follow-ups.")

        else:

            for _, item in follow_ups.iterrows():

                with st.container(border=True):

                    st.write(item["university"])
                    st.write(
                        item["next_action"]
                        or "Follow up with university"
                    )

                    due = date.fromisoformat(
                        item["follow_up_date"]
                    )

                    if due < date.today():
                        st.warning(
                            f"Overdue: {due}"
                        )
                    else:
                        st.caption(f"Due: {due}")

                    if st.button(
                        "Mark Completed",
                        key=f"follow_up_{item['note_id']}"
                    ):

                        save_data("""
                            UPDATE university_notes
                            SET follow_up_status = 'Completed'
                            WHERE note_id = ?
                        """, (int(item["note_id"]),))

                        st.rerun()

"""The grade table: your classes, credits, grades, and GPA. Tasks 1–3.

Streamlit topics: st.metric, st.dataframe, st.form, st.data_editor, session state
Docs: https://docs.streamlit.io/develop/api-reference/data/st.metric
      https://docs.streamlit.io/develop/api-reference/data/st.dataframe
      https://docs.streamlit.io/develop/api-reference/execution-flow/st.form
      https://docs.streamlit.io/develop/api-reference/data/st.data_editor

Your classes live in session state (state.COURSES). Change them there and the
table, GPA, and chat bot all update on the next rerun.
"""

import pandas as pd
import streamlit as st

from lib import gpa, state  # noqa: F401  (you'll use state)
from ui import todo


def render(courses: pd.DataFrame) -> None:
    st.subheader("My grades")
    show_summary(courses)
    show_table(courses)
    add_course_form()
    edit_courses()


def show_summary(courses: pd.DataFrame) -> None:
    """Numbers at the top: GPA and credits."""
    current = gpa.gpa(courses)
    gpa_col, done_col, left_col = st.columns(3)
    gpa_col.metric("GPA", "—" if current is None else f"{current:.2f}")
    done_col.metric("Credits earned", gpa.graded(courses)["credits"].sum())
    left_col.metric("Credits in progress", gpa.in_progress(courses)["credits"].sum())


def show_table(courses: pd.DataFrame) -> None:
    """Draw the course table."""
    table = gpa.add_points_column(courses)

    # TODO(Task 1b): make the table easier to read. Do all three:
    #   1. Show "In progress" instead of a blank grade.
    #        table["grade"] = table["grade"].fillna(gpa.IN_PROGRESS)
    #   2. Pass column_config= to st.dataframe:
    #        - capitalized titles: "Course", "Credits", "Grade", "Points"
    #        - "credits" as st.column_config.NumberColumn with format="%d"
    #        - "points" as st.column_config.NumberColumn with format="%.1f"
    #   3. Color the "grade" column: A's green, B's blue, C's orange, D and F red.
    #      Hint: table.style.map(color_function, subset=["grade"]),
    #      where color_function returns a CSS string like "color: green".
    st.dataframe(table, hide_index=True, width="stretch")


def add_course_form() -> None:
    """A form to add a class and its grade."""
    with st.form("add_course", clear_on_submit=True):
        course_col, credits_col, grade_col = st.columns(3)
        course = course_col.text_input("Course")
        credits = credits_col.number_input("Credits", min_value=1, max_value=6, value=3, step=1)
        grade = grade_col.selectbox("Grade", [gpa.IN_PROGRESS, *gpa.GRADE_POINTS])
        submitted = st.form_submit_button("Add class", icon=":material/add:")

    if submitted:
        course = course.strip()
        courses = state.get(state.COURSES)

        if not course:
            st.error("Course name cannot be empty.")
            return
        if course.lower() in courses["course"].str.lower().tolist():
            st.error("That course is already in the table.")
            return

        new_row = pd.DataFrame([{
            "course": course,
            "credits": credits,
            "grade": None if grade == gpa.IN_PROGRESS else grade,
        }])
        state.set(state.COURSES, pd.concat([courses, new_row], ignore_index=True))
        st.rerun()


def edit_courses() -> None:
    """Change or delete classes already in the table."""
    courses = state.get(state.COURSES)

    with st.expander("Edit courses"):
        edited = st.data_editor(
            courses,
            num_rows="dynamic",
            key=f"editor_{state.get(state.EDITOR_VERSION)}",
            hide_index=True,
            column_config={
                "course": st.column_config.TextColumn("Course"),
                "credits": st.column_config.NumberColumn(
                    "Credits", min_value=1, max_value=6, step=1
                ),
                "grade": st.column_config.SelectboxColumn(
                    "Grade",
                    options=[gpa.IN_PROGRESS, *gpa.GRADE_POINTS],
                ),
            },
        )

        if st.button("Save changes", icon=":material/save:"):
            edited["grade"] = edited["grade"].replace(gpa.IN_PROGRESS, None)
            state.set(state.COURSES, edited)
            state.set(
                state.EDITOR_VERSION,
                state.get(state.EDITOR_VERSION) + 1,
            )
            st.rerun()

        st.divider()
        course_names = courses["course"].tolist()
        if course_names:
            course_to_delete = st.selectbox("Class to delete", course_names)
            if st.button(
                "Delete class",
                icon=":material/delete:",
                type="secondary",
            ):
                updated = courses[
                    courses["course"].str.lower()
                    != course_to_delete.lower()
                ].reset_index(drop=True)
                state.set(state.COURSES, updated)
                state.set(
                    state.EDITOR_VERSION,
                    state.get(state.EDITOR_VERSION) + 1,
                )
                st.rerun()
        else:
            st.caption("No classes to delete.")

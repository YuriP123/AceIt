"""GPA Calculator home page."""

import streamlit as st

from lib import gpa, state
from ui import chat, grade_table

if "username" not in st.session_state:
    st.session_state.username = ""

with st.sidebar:
    st.write(f"Logged in as **{st.session_state.username}**")
    if st.button("Log out", icon=":material/logout:", width="stretch"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()

# Must run before anything reads session state.
state.init_state()

if state.get(state.COURSES) is None:
    state.set(state.COURSES, gpa.load_courses())

courses = state.get(state.COURSES)

st.title("🎓 GPA Calculator")
table_col, chat_col = st.columns([3, 2], gap="large")

with table_col:
    grade_table.render(courses)

with chat_col:
    chat.render(courses)

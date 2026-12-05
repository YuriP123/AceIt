"""Home page. This file is finished (Henry builds this page in his folder).

You don't need to change it. Once your login works, you'll land here.
"""

import streamlit as st

st.logo("assets/logo.png")
with st.sidebar:
    st.write(f"Logged in as **{st.session_state.username}**")
    if st.button("Log out", icon=":material/logout:"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()

st.image("assets/banner.png", width="stretch")
st.title(f"Welcome, {st.session_state.username}! 👋")

st.subheader("Click counter")
if "clicks" not in st.session_state:
    st.session_state.clicks = 0
if st.button("Click me"):
    st.session_state.clicks += 1
st.metric("Clicks", st.session_state.clicks)

st.subheader("My notes")
if "notes" not in st.session_state:
    st.session_state.notes = []

with st.form("add_note", clear_on_submit=True):
    note = st.text_input("New note")
    added = st.form_submit_button("Add")
if added and note:
    st.session_state.notes.append(note)

if not st.session_state.notes:
    st.caption("No notes yet.")
for saved_note in st.session_state.notes:
    st.write(f"- {saved_note}")

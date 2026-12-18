"""Login page for the AceIt app."""

import streamlit as st

USERS = {
    "victor": "victor123",
    "henry": "henry123",
    "admin": "password",
}
MAX_ATTEMPTS = 3

if "failed_attempts" not in st.session_state:
    st.session_state.failed_attempts = 0

st.title("Log in to Aceit!")

locked = st.session_state.failed_attempts >= MAX_ATTEMPTS
if locked:
    st.error("Too many wrong tries. The form is locked.")

with st.form("login"):
    username = st.text_input("Username", disabled=locked)
    password = st.text_input("Password", type="password", disabled=locked)
    submitted = st.form_submit_button("Log in", disabled=locked)

if submitted:
    if USERS.get(username) == password:
        st.session_state.logged_in = True
        st.session_state.username = username
        st.session_state.failed_attempts = 0
        st.rerun()

    st.session_state.failed_attempts += 1
    tries_left = MAX_ATTEMPTS - st.session_state.failed_attempts
    if tries_left <= 0:
        st.rerun()
    st.error(f"Wrong username or password. {tries_left} tries left.")

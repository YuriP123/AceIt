"""Login page. This file is finished (Victor builds this page in his folder).

You don't need to change it. Log in with  henry / henry123
"""

import streamlit as st

# Accounts that can log in. A real app would never store passwords like this!
USERS = {
    "victor": "Vl09/06/11",
    "henry": "henry123",
    "admin": "password",
}
MAX_ATTEMPTS = 3

if "failed_attempts" not in st.session_state:
    st.session_state.failed_attempts = 0

_, middle, _ = st.columns([1, 1, 1])
middle.image("assets/logo.png", width=150)

st.title("Log in to Aceit!")

locked = st.session_state.failed_attempts >= MAX_ATTEMPTS
if locked:
    st.error("Too many wrong tries. The form is locked.")

with st.form("login"):
    username=st.text_input("Enter username")
    password=st.text_input("Enter password")
    Login=st.button("Login")


if submitted:
    if USERS.get(username) == password:
        st.session_state.isLogged = True
        st.session_state.username=username
        st.session_state.login_attempt=0
        st.rerun()
    else:
        st.session_state.failed_attempts += 1
        tries_left = MAX_ATTEMPTS - st.session_state.failed_attempts
        if tries_left == 0:
            st.rerun()
        st.error(f"Wrong username or password. {tries_left} tries left.")

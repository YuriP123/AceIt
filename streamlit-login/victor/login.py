"""Login page: VICTOR'S TASKS. See TASKS.md.

Streamlit docs you'll need:
- st.image:            https://docs.streamlit.io/develop/api-reference/media/st.image
- st.columns:          https://docs.streamlit.io/develop/api-reference/layout/st.columns
- st.form:             https://docs.streamlit.io/develop/api-reference/execution-flow/st.form
- st.text_input:       https://docs.streamlit.io/develop/api-reference/widgets/st.text_input
- st.session_state:    https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state
- st.rerun:            https://docs.streamlit.io/develop/api-reference/execution-flow/st.rerun
"""

import streamlit as st

# Accounts that can log in. A real app would never store passwords like this!
USERS = {
    "victor": "victor123",
    "henry": "henry123",
    "admin": "password",
}
MAX_ATTEMPTS = 3

# TODO(Task 1): Show the logo.
#   - Show the image at "assets/logo.png" with st.image. Use width=150.
#   - Then center it: make three columns with st.columns([1, 1, 1])
#     and put the image in the middle one.

st.title("Log in")

# TODO(Task 2): Build the login form.
#   - Start a form with:  with st.form("login"):
#   - Inside the form, add:
#       a text input for the username
#       a text input for the password (type="password" hides the letters)
#       a submit button:  submitted = st.form_submit_button("Log in")
#   - Delete the st.info line below when you're done.
st.info("🛠️ Task 2: the login form goes here.")

# TODO(Task 3): Check the username and password.
#   - Only do this when `submitted` is True.
#   - If USERS.get(username) == password:
#       set st.session_state.logged_in to True
#       set st.session_state.username to the username
#       call st.rerun() so the app switches to the home page right away
#   - Otherwise, show st.error("Wrong username or password.")

# TODO(Task 4): Lock the form after 3 wrong tries.
#   - Near the top of the file, create st.session_state.failed_attempts = 0,
#     but only if it doesn't exist yet. (Look at streamlit_app.py to see how.)
#   - On a wrong password, add 1 to it, and show how many tries are left.
#   - Before the form:  locked = st.session_state.failed_attempts >= MAX_ATTEMPTS
#     If locked, show an st.error. Pass disabled=locked to both inputs and the button.
#   - On the 3rd wrong try, call st.rerun() so the form locks right away.

"""App entry point. This file is finished: you don't need to change it.

Streamlit reruns this whole file, top to bottom, every time you click
something. Normal variables start over on every rerun. st.session_state is
the only thing that survives between reruns.
"""

import streamlit as st

st.set_page_config(page_title="My App", page_icon="assets/logo.png")

# Create these keys once, the first time the app runs.
# login.py sets them when someone logs in; home.py reads them.
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""

login_page = st.Page("login.py", title="Log in", icon=":material/login:")
home_page = st.Page("home.py", title="Home", icon=":material/home:")

# Show only the login page until someone logs in.
if st.session_state.logged_in:
    page = st.navigation([home_page])
else:
    page = st.navigation([login_page])

page.run()

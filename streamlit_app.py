"""App entry point: log in before opening the GPA Calculator."""

import streamlit as st

st.set_page_config(page_title="AceIt", page_icon="🎓", layout="wide")

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""

login_page = st.Page("pages/login.py", title="Log in", icon=":material/login:")
home_page = st.Page("pages/home.py", title="GPA Calculator", icon=":material/calculate:")

page = st.navigation([home_page, login_page]) if st.session_state.logged_in else st.navigation([login_page])
page.run()

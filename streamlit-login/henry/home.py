"""Home page: HENRY'S TASKS. See TASKS.md.

Log in with  henry / henry123  to get here.

Streamlit docs you'll need:
- st.image:            https://docs.streamlit.io/develop/api-reference/media/st.image
- st.logo:             https://docs.streamlit.io/develop/api-reference/media/st.logo
- st.button:           https://docs.streamlit.io/develop/api-reference/widgets/st.button
- st.metric:           https://docs.streamlit.io/develop/api-reference/data/st.metric
- st.form:             https://docs.streamlit.io/develop/api-reference/execution-flow/st.form
- st.session_state:    https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state
- st.sidebar:          https://docs.streamlit.io/develop/api-reference/layout/st.sidebar
"""

import streamlit as st

# TODO(Task 1): Banner and welcome message.
#   - Show "assets/banner.png" with st.image. Use width="stretch" to fill the page.
st.image("background.png",caption="blue",alt="calculator",width="stretch")
#   - Change the title below to say "Welcome, <name>!"
#     The name of whoever logged in is in st.session_state.username.
st.title("Home")

# TODO(Task 2): Click counter.
#   Part A: do it the "wrong" way first.
#     clicks = 0
#     if st.button("Click me"):
#         clicks += 1
#     st.metric("Clicks", clicks)
#   Click it 3 times. What number do you see? Why? (Write your answer in TASKS.md.)
#
#   Part B: fix it with session state.
#     - Create st.session_state.clicks = 0, but only if it doesn't exist yet.
#     - Add 1 to st.session_state.clicks when the button is clicked.
#     - Show st.session_state.clicks in the st.metric.

# TODO(Task 3): Notes list.
#   - Create st.session_state.notes = [] (an empty list), only if it doesn't exist yet.
#   - Make a form:  with st.form("add_note", clear_on_submit=True):
#       a text input for the note, and  added = st.form_submit_button("Add")
#   - If `added` is True and the note isn't empty, append it to st.session_state.notes.
#   - Show every note with a for loop and st.write.

# TODO(Task 4): Sidebar and log out.
#   - Show the logo in the top corner: st.logo("assets/logo.png")
#   - Inside  with st.sidebar:
#       write "Logged in as <name>"
#       add a "Log out" button. When it's clicked:
#           set st.session_state.logged_in to False
#           set st.session_state.username to ""
#           call st.rerun() so the app goes back to the login page

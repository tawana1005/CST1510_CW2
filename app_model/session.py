"""
session.py - Week 11: remember who is logged in. (st.session_state survives page reruns.)
"""

import streamlit as st


def init_session():
    """Make sure the three login values exist."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""


def log_in(username, role):
    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role


def log_out():
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""


def require_login():    #
    """Display this at the top of every page that needs a login, if logged out then the page stops here."""
    init_session()
    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop()
    # I added a function to also show the role, so that the user can see what they are allowed to do
    st.sidebar.write(f"Logged in as **{st.session_state['username']}** ({st.session_state['role']})")
    # log out button on every protcteed page for improved user interaction
    if st.sidebar.button("Log out", key="sidebar_logout"):  # key makes this button unique
        log_out()  
        st.rerun()  


def require_role(required_role):
    """Like require_login, but the user must also have a specific role, which is "admin"."""
    require_login()  # first check if are they logged in and stops the page if not
    if st.session_state["role"] != required_role:  # logged in, but the role is not the required role
        st.error(  # red message explaining why they can't see the page
            f"Only {required_role} accounts can use this page. "
            f"You are logged in as a {st.session_state['role']}."
        )
        st.stop()  # end the page here; nothing below it runs
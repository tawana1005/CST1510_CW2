"""
session.py - Week 11: remember who is logged in. (st.session_state survives page reruns.)
"""

import streamlit as st
import base64
import html

from app_model.db import connect_database
from app_model.users import get_profile_picture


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



def require_login():
    """Check login status and display the user's sidebar profile."""

    init_session()

    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop()

    username = st.session_state["username"]
    role = st.session_state["role"]

    # Retrieve the user's saved profile picture
    conn = connect_database()
    profile_picture = get_profile_picture(conn, username)
    conn.close()

    # Display a circular profile picture or initials
    if profile_picture:
        image_base64 = base64.b64encode(profile_picture).decode("utf-8")

        if profile_picture.startswith(b"\x89PNG"):
            image_type = "image/png"
        else:
            image_type = "image/jpeg"

        avatar = f"""
            <img src="data:{image_type};base64,{image_base64}"
            style="width:65px;height:65px;border-radius:50%;
            object-fit:cover;border:2px solid #D4C1A9;">
        """
    else:
        initials = html.escape(username[:2].upper())
        avatar = f"""
            <div style="width:65px;height:65px;border-radius:50%;
            background:#655044;color:white;display:flex;
            align-items:center;justify-content:center;
            font-size:22px;font-weight:bold;">
                {initials}
            </div>
        """

    st.sidebar.markdown(avatar, unsafe_allow_html=True)
    st.sidebar.markdown(f"**{html.escape(username)}**")
    st.sidebar.caption(f"{html.escape(role.title())} account")

    if st.sidebar.button("Log out", key="sidebar_logout"):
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
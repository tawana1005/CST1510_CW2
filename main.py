"""
main.py - Week 11: the home page. Register and log in here.

Run it:  streamlit run main.py
"""

import streamlit as st

from pathlib import Path
from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user, get_security_question, verify_security_answer, reset_password

st.set_page_config(page_title="CST1510 Data App", layout="wide")

css_path = Path(".streamlit/style.css") # to locate the css file containing my app's custom styling
with open(css_path) as f:   # open css file and read its stytling instructions
    # apply the css styling to the streamlit app
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
init_session()

conn = connect_database()
create_user_table(conn)

st.title("CST1510 Data App")

if st.session_state["logged_in"]:
    # Get the logged-in user's username
    username = st.session_state["username"]
    # Get the first letter of the username
    initials = username[0].upper()
    # Display the user's initials in the sidebar
    with st.sidebar:
        st.markdown(
            f'<div class="profile-avatar">{initials}</div>', 
            unsafe_allow_html=True
        )
        st.write(username)

    st.subheader(f"Welcome back, {st.session_state['username']}.")  # a short welcome back message for the user
    st.write("Monitor, explore and manage your GitHub repository data") # a short explanation of what the application does
    st.write("Select an option below:")

    # creating buttons so that  user can simply click on the name of where they want to go 

    col1, col2, col3 = st.columns(3)    # creating three columns to navigate the three pages

# Data 
    with col1:
        with st.container(border=True):
            st.subheader("Data")
            st.write("Explore and search GitHub repository records.")
            st.page_link("pages/1_Data.py", label="Open Data")

# Dashboard
    with col2:
        with st.container(border=True):
            st.subheader("Dashboard")
            st.write("View charts and analyse repository information.")
            st.page_link("pages/2_Dashboard.py", label="Open Dashboard")

# Manage
    with col3:
        with st.container(border=True):
            st.subheader("Manage")
            st.write("Add, edit and delete repository records.")
            st.page_link("pages/3_Manage.py", label="Manage Data")

    if st.button("Log out"):    # if the current user wants to log out
        log_out()
        st.rerun()
else:
    st.write("Sign in or create an account to access the repositories.")
    login_tab, register_tab, recovery_tab = st.tabs(["Log in", "Register", "Forgot Password"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            ok, message = login_user(conn, username, password)
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])          # the username and role stored in the database
                st.rerun()
            else:
                st.error(message)

    with register_tab:
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")

            # the user can select a security question for password recovery
            security_question = st.selectbox(
                "Choose a security question",
                [
                    "What was the name of your first school?",
                    "What was the name of your first pet?",
                    "What city were you born in?",
                    "What was your childhood nickname?"
                ]
            )

            # getting the answer that will be used to verify the user's identity
            security_answer = st.text_input("Your answer")
            registered = st.form_submit_button("Register")

        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = register_user(conn, new_name, new_password, security_question, security_answer)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

    # in case user forgets their password, i added a recovery section
    with recovery_tab:
        # Displaying the recovery heading
        st.subheader("Reset your password")
        # Asking the user for their username
        recovery_username = st.text_input(
            "Enter your username",
            key="recovery_username"
        )
        # Retrieve the security question when requested
        if st.button("Find my security question"):
            question = get_security_question(conn, recovery_username)
            # Checking if the account exists
            if question:
                st.session_state["recovery_question"] = question
                st.success("Security question found.")
            else:
                st.error("Account not found, please try again.")

        # Display the registered security question
        if "recovery_question" in st.session_state:
            st.info(st.session_state["recovery_question"])

        # Asking the user to prove their identity
        if "recovery_question" in st.session_state:

            # Create a form for submitting the security answer
            with st.form("verify_recovery_form"):
                answer = st.text_input("Enter your security answer")
                verify = st.form_submit_button("Verify answer")
            # Checking the submitted answer against the stored hash
            if verify:
                if verify_security_answer(conn, recovery_username, answer):
                    # Remember which account passed verification
                    st.session_state["recovery_verified_username"] = recovery_username.strip()
                    st.success("Identity verified! You can now reset your password.")

                else:
                    st.error("Incorrect security answer.")

        # Show the password reset form after identity verification
        if "recovery_verified_username" in st.session_state:
            # Make sure the user has not changed the username
            if recovery_username.strip() == st.session_state["recovery_verified_username"]:
                # Collect the replacement password
                with st.form("reset_password_form"):
                    new_password = st.text_input(
                        "Enter your new password",
                        type="password"
                    )
                    confirm_password = st.text_input(
                        "Confirm your new password",
                        type="password"
                    )

                    reset = st.form_submit_button("Reset password")
                # Process the password reset
                if reset:
                    # Check that both passwords match
                    if new_password != confirm_password:
                        st.error("The passwords do not match.")
                    # Update the password after checking its strength
                    elif reset_password(
                        conn,
                        st.session_state["recovery_verified_username"],
                        new_password
                    ):
                        st.success("Password reset successful! You can now log in.")
                        # Clear recovery information after successful reset
                        del st.session_state["recovery_verified_username"]
                        del st.session_state["recovery_question"]

                    else:
                        st.error(
                            "Password must have at least 8 characters, "
                            "an uppercase letter, a lowercase letter, "
                            "a number and a special character."
                        )

            else:
                st.warning("Username changed. Please verify your identity again.")

conn.close()

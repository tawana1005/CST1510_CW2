"""
main.py - Week 11: the home page. Register and log in here.

Run it:  streamlit run main.py
"""

import streamlit as st
import base64

from pathlib import Path
from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user, get_security_question, verify_security_answer, reset_password, get_profile_picture, add_user, generate_hash
from app_model.records import load_csv
from app_model.ui import floating_ai_button

st.set_page_config(page_title="CST1510 - Data and AI App, Intelligence Workspace", layout="wide")

css_path = Path(".streamlit/style.css") # to locate the css file containing my app's custom styling
with open(css_path) as f:   # open css file and read its stytling instructions
    # apply the css styling to the streamlit app
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
init_session()
if not st.session_state["logged_in"]:
    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"] {
            display: none;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

conn = connect_database()
create_user_table(conn)

# Restore the initial administrator if the cloud database is empty
if (
    "INITIAL_ADMIN_PASSWORD" in st.secrets
    and "INITIAL_ADMIN_SECURITY_ANSWER" in st.secrets
):
    admin_username = "tawana_admin"

    if get_user(conn, admin_username) is None:
        add_user(
            conn,
            admin_username,
            generate_hash(st.secrets["INITIAL_ADMIN_PASSWORD"]),
            "What is your administrator recovery answer?",
            generate_hash(
                st.secrets["INITIAL_ADMIN_SECURITY_ANSWER"].strip().lower()
            ),
            role="admin"
        )

records_table = conn.execute(
    "SELECT name FROM sqlite_master WHERE type='table' AND name='records'"
).fetchone()

if records_table is None:
    csv_path = Path(__file__).parent / "DATA" / "raw.csv"

    if csv_path.exists():
        load_csv(conn, csv_path)
    else:
        st.error("Repository dataset not found.")

st.title("CST1510 - Data and AI App, Intelligence Workspace")

if st.session_state["logged_in"]:

    username = st.session_state["username"]
    profile_picture = get_profile_picture(conn, username)

    with st.sidebar:
        if profile_picture:
            image_base64 = base64.b64encode(profile_picture).decode("utf-8")

            if profile_picture.startswith(b"\x89PNG"):
                image_type = "image/png"
            else:
                image_type = "image/jpeg"

            st.markdown(
                f"""
                <img src="data:{image_type};base64,{image_base64}"
                style="width:65px;height:65px;border-radius:50%;
                object-fit:cover;border:2px solid #D4C1A9;">
                """,
                unsafe_allow_html=True
            )
        else:
            initials = username[:2].upper()
            st.markdown(
                f'<div class="profile-avatar">{initials}</div>',
                unsafe_allow_html=True
            )

        st.write(username)


    # Welcome section on main page
    st.markdown(
        """
        <div class="home-hero">
            <p class="eyebrow">GITHUB REPOSITORY INTELLIGENCE</p>
            <h2>Your intelligence workspace.</h2>
            <p>
                Explore repositories, analyse community engagement
                and discover insights through AI-powered assistance.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.caption(f"Welcome back, {username}.")
    st.subheader("Explore the workspace")

    # Navigation cards
    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        with st.container(border=True):
            st.markdown(
                '<div class="home-card-title"> Data Explorer</div>',
                unsafe_allow_html=True
            )
            st.markdown(
                '<div class="home-card-description">'
                'Search repositories, filter programming languages and explore repository records.'
                '</div>',
                unsafe_allow_html=True
            )
            st.page_link("pages/1_Data.py", label="Explore Data")

    with col2:
        with st.container(border=True):
            st.markdown(
                '<div class="home-card-title">Intelligence Dashboard</div>',
                unsafe_allow_html=True
            )
            st.markdown(
                '<div class="home-card-description">'
                'Analyse repository by popularity, stars, forks and programming language.'
                '</div>',
                unsafe_allow_html=True
            )
            st.page_link("pages/2_Dashboard.py", label="View Dashboard")

    with col3:
        with st.container(border=True):
            st.markdown(
                '<div class="home-card-title">Data Management</div>',
                unsafe_allow_html=True
            )
            st.markdown(
                '<div class="home-card-description">'
                'Manage repository records and maintain your workspace data.'
                '</div>',
                unsafe_allow_html=True
            )
            st.page_link("pages/3_Manage.py", label="Manage Records")

    if st.button("Log out"):    # if the current user wants to log out
        log_out()
        st.rerun()
else:
    left, right = st.columns([1, 1], gap="large")

    with left:
        st.markdown(
            """
<div class="login-welcome">
<p class="login-eyebrow">Data and AI Application, Intelligence Workspace</p>
<h2>Welcome to your workspace.</h2>
<p>Your central hub for repository intelligence, data exploration and smarter insights.</p>
<div class="login-features">
<div class="login-feature">
<span>01</span>
<p>GitHub Repository Analysis</p>
</div>
<div class="login-feature">
<span>02</span>
<p>AI Assistance</p>
</div>
<div class="login-feature">
<span>03</span>
<p>Secure User Management</p>
</div>
</div>
</div>
            """,
            unsafe_allow_html=True
        )

    with right:
        login_tab, register_tab, recovery_tab = st.tabs(
            ["Log in", "Register", "Forgot Password"]
        )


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
            st.subheader("Reset your password")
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

            if "recovery_question" in st.session_state:
                st.info(st.session_state["recovery_question"])

            # Asking the user to prove their identity
            if "recovery_question" in st.session_state:

                with st.form("verify_recovery_form"):
                    answer = st.text_input("Enter your security answer")
                    verify = st.form_submit_button("Verify answer")
                # Checking the submitted answer against the stored hash
                if verify:
                    if verify_security_answer(conn, recovery_username, answer):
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
        
                    if reset:
                        if new_password != confirm_password:
                            st.error("The passwords do not match.")
                        # Update the password after checking its strength
                        elif reset_password(
                            conn,
                            st.session_state["recovery_verified_username"],
                            new_password
                        ):
                            st.success("Password reset successful! You can now log in.")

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

floating_ai_button()
conn.close()

"""
pages/4_Users.py - Week 11 improvement to make admins able to see all users and change a role.
"""

import pandas as pd  
import streamlit as st  

from app_model.db import connect_database  # opening app.db
from app_model.session import require_role  # login check plus role check
from app_model.users import delete_user, get_all_users, update_role  

st.set_page_config(page_title="Users", layout="wide")  # tab title, full width
require_role("admin")  # a security measure to allow only admins, regular users can not access

st.title("Manage users")  
conn = connect_database()  # open the database

if "flash" in st.session_state:  # a message was saved before the refresh
    st.success(st.session_state.pop("flash"))  # show it, and remove it so it only appears once

# Show all users
rows = get_all_users(conn)  # every column of every user, including password hashes
# Keep ONLY the safe columns by position: 0 = id, 1 = username, 3 = role.
# The password hash and the security answer hash must never be displayed.
table = pd.DataFrame([(r[0], r[1], r[3]) for r in rows], columns=["id", "username", "role"])
st.dataframe(table, hide_index=True)  # display the table

# Change a role
st.subheader("Change a role")  
with st.form("role_form"):  
    username = st.selectbox("User", table["username"])  # dropdown of existing usernames
    new_role = st.selectbox("New role", ["user", "admin"])  # only these two roles are allowed
    saved = st.form_submit_button("Save role")  # the button

if saved:  # the button was pressed
    # As a safety measure an admin must not remove their own admin role, or nobody could manage users
    if username == st.session_state["username"] and new_role != "admin":
        st.error("You cannot remove your own admin role.")  # refuse
    else:
        update_role(conn, username, new_role) 
        st.success(f"{username} is now a {new_role}. They must log in again for it to apply.")

# Deleting a user
st.subheader("Delete a user")  
del_name = st.selectbox("User to delete", table["username"], key="del_user")  # which user
st.write("You are about to delete this account:")  # warning text
st.dataframe(table[table["username"] == del_name], hide_index=True)  # showing that user's row
sure = st.checkbox(f"Yes, delete {del_name} for good", key="del_sure")  # confirmation names the user

if st.button("Delete user", disabled=not sure):  # greyed out until the box is ticked
    admin_count = (table["role"] == "admin").sum()  # how many admins exist
    target_role = table.loc[table["username"] == del_name, "role"].iloc[0]  # the role of the chosen user
    if del_name == st.session_state["username"]:  # SAFETY 1: deleting yourself
        st.error("You cannot delete your own account.")
    elif target_role == "admin" and admin_count == 1:  # SAFETY 2: deleting the last admin
        st.error("You cannot delete the last admin.")
    else:  # both safety checks passed
        delete_user(conn, del_name)  # Week 10 function: DELETE FROM users WHERE username = ?
        st.session_state["flash"] = f"Deleted user {del_name}."  # save a message for after the refresh
        st.rerun()  # refresh the page so the table no longer lists them

conn.close()  # close the database connection
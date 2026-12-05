"""
pages/3_Manage.py - Week 11: add, edit and delete rows.
"""

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record
from app_model.session import require_role

st.set_page_config(page_title="Manage", layout="wide")
require_role("admin")   # i want only admins to be able to manage the data

st.title("Manage the data")
conn = connect_database()

df = get_all_records(conn)
if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

columns = get_columns(conn)
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}

add_tab, edit_tab, delete_tab = st.tabs(["Add a row", "Edit a value", "Delete a row"])

with add_tab:
    with st.form("add_form"):
        values = {}
        for column in columns:
            if is_number[column]:
                values[column] = st.number_input(column, value=0.0)
            else:
                values[column] = st.text_input(column)
        if st.form_submit_button("Add row"):    # user presses the button
            new_name = str(values["full_name"]).strip() # name typed by user ith spaces at the ends removed
            if new_name == "":  # user did not type anything
                st.error(f"full_name can not be empty.")    # can not proceed if full name is not entered so nothing is saved
            elif new_name in df["full_name"].values:    # perhaps the user enters a full_name that is already in the table
                st.error(f"A row with full_name '{new_name}' already exists.")  # disallow a duplicate and notify user if ro is already available
            else:   # both checks ae good sp user can proceed to create
                values["full_name"] = new_name
                add_record(conn, values)
                st.success("Row added.")

with edit_tab:
    row_id = st.number_input("row_id (shown on the Data page)", min_value=1, step=1, key="edit_id")
    column = st.selectbox("Column to change", columns, key="edit_col")
    if is_number[column]:
        new_value = st.number_input("New value", value=0.0, key="edit_number")
    else:
        new_value = st.text_input("New value", key="edit_text")
    if st.button("Save change"):
        if update_record(conn, int(row_id), column, new_value):
            st.success("Updated.")
        else:
            st.error("No row has that id.")

with delete_tab:  # the "Delete a row" tab, making sure that only the intended row is deleted and no mistake deleting
    delete_id = st.number_input("row_id of the row to delete", min_value=1, step=1, key="delete_id")  # which row
    # user can now look the row up first, so they see exactly what will be deleted
    match = df[df["row_id"] == int(delete_id)]  # df is the table loaded at the top; keep only the row with this id

    if match.empty:  # no row has this id
        st.warning("No row has that id.")  # tell the user now, before they try to delete
    else:  # if the row exists
        st.write("You are about to delete this row:")  # warning text shown to the user
        st.dataframe(match, hide_index=True)  # show the full row so the user can check it
        name = match.iloc[0]["full_name"]  # the full_name of that row, used in the messages below
        sure = st.checkbox(f"Yes, I am sure I want to delete row {int(delete_id)} ({name}) for good")  # confirmation names the row
        if st.button("Delete row", disabled=not sure):  # button stays grey until the box is ticked
            if delete_record(conn, int(delete_id)):  
                st.success(f"Deleted row {int(delete_id)} ({name}).")  # success message names the row
            else:
                st.error("Nothing was deleted.")  #in the event that the row vanished in between

conn.close()

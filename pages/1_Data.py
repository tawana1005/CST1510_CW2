"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# search
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)

# filter the stars
if len(df) > 1:     # skips the slider if bbelo 2 because it needs 2 ros to have a range
    low = int(df["stars"].min())    # smallest star count among the rows shown
    high = int(df["stars"].max())   # largest star count among the rows shown
    if low < high:  # the to ends must differ, slider crashes if both ends are equal
        chosen = st.slider("Stars range", low, high, (low, high))   # chosen is the pair of values chosen by user
        df = df[df["stars"].between(chosen[0], chosen[1])]  # keep only rows with stars inside the rannge

# sort
sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
st.dataframe(df, hide_index=True)
conn.close()

"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login
from app_model.ui import app_styles, floating_ai_button

st.set_page_config(page_title="Data", layout="wide")
app_styles()
require_login()
floating_ai_button()

st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)

# filtering by programming language
languages = sorted(df["language"].dropna().unique())

selected_language = st.selectbox(
    "Filter by programming language",
    ["All"] + languages
)

if selected_language != "All":
    df = df[df["language"] == selected_language]

if len(df) > 1:     # skips the slider if bbelo 2 because it needs 2 ros to have a range
    low = int(df["stars"].min())  
    high = int(df["stars"].max())  
    if low < high:  # the to ends must differ otherise slider crashes if both ends are equal
        chosen = st.slider("Stars range", low, high, (low, high))   # chosen is the pair of values chosen by user
        df = df[df["stars"].between(chosen[0], chosen[1])]  # keep only rows with stars inside the rannge

# Filter repositories by fork count
if len(df) > 1:
    fork_values = df["fork_count"].fillna(0)
    low_forks = int(fork_values.min())
    high_forks = int(fork_values.max())

    if low_forks < high_forks:
        selected_forks = st.slider(
            "Forks range",
            low_forks,
            high_forks,
            (low_forks, high_forks)
        )
        df = df[
            df["fork_count"].fillna(0).between(
                selected_forks[0],
                selected_forks[1]
            )
        ]

sort_options = [
    column for column in df.columns
    if column != "row_id"
]
# Making stars to be the default sorting column
default_sort = sort_options.index("stars")
sort_column = st.selectbox(
    "Sort by",
    sort_options,
    index=default_sort
)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(
    sort_column,
    ascending=not largest_first
)

st.subheader("Quick Overview")
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Repositories", len(df))
with col2:
    st.metric("Total Stars", f"{df['stars'].sum():,}")
with col3:
    st.metric("Total Forks", f"{df['fork_count'].sum():,}")

# Adding repository visualisation
st.subheader("Repository Insights")
col1, col2 = st.columns(2)

with col1:
    st.write("Programming Language Distribution")
    language_counts = (
        df["language"]
        .fillna("Unknown")
        .value_counts()
    )
    st.bar_chart(language_counts)

with col2:
    st.write("Top 10 Repositories by Stars")
    top_repositories = (
        df.nlargest(10, "stars")
        .sort_values("stars")
        .set_index("full_name")[["stars"]]
    )
    st.bar_chart(top_repositories, horizontal=True)

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
st.dataframe(df, hide_index=True)
conn.close()

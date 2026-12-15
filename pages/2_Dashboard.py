"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.ui import floating_ai_button

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()
floating_ai_button()

st.title("GitHub Intelligence Dashboard")
st.caption(
    "An overview of repository activity, "
    "data and technology distribution."
)
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# Calculate overall repository statistics
total_repositories = len(df)
total_stars = int(df["stars"].fillna(0).sum())
total_forks = int(df["fork_count"].fillna(0).sum())
total_languages = df["language"].nunique()
# Display the main dashboard metrics
st.subheader("Repository Overview")
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Repositories", f"{total_repositories:,}")
col2.metric("Total Stars", f"{total_stars:,}")
col3.metric("Total Forks", f"{total_forks:,}")
col4.metric("Programming Languages", total_languages)

st.divider()

st.subheader("Explore Repositories")
filter1, filter2 = st.columns([2, 1])
available_languages = sorted(
    df["language"].fillna("Unknown").unique()
)
with filter1:
    selected_languages = st.multiselect(
        "Programming languages",
        available_languages,
        default=available_languages
    )

# Finding the highest star count
max_stars = int(df["stars"].fillna(0).max())
with filter2:
    minimum_stars = st.number_input(
        "Minimum stars",
        min_value=0,
        max_value=max_stars,
        value=0,
        step=1
    )
filtered_df = df.copy()
filtered_df["language"] = filtered_df["language"].fillna("Unknown")
filtered_df = filtered_df[
    filtered_df["language"].isin(selected_languages)
    & (filtered_df["stars"].fillna(0) >= minimum_stars)
]

st.caption(
    f"Showing {len(filtered_df):,} of {len(df):,} repositories."
)
if filtered_df.empty:
    st.warning("No repositories match your selected filters.")
    st.stop()

# grouping repository statistics by programming language
language_summary = (
    filtered_df.assign(language=df["language"].fillna("Unknown"))
    .groupby("language")
    .agg(
        repositories=("full_name", "count"),
        stars=("stars", "sum"),
        forks=("fork_count", "sum")
    )
    .sort_values("repositories", ascending=True)
)
st.subheader("Repository Analysis")
# Show the number of repositories in each language
left, right = st.columns(2)

with left:
    st.markdown("**Repositories by Language**")
    st.bar_chart(language_summary["repositories"])

with right:
    st.markdown("**Total Stars by Language**")
    st.bar_chart(language_summary["stars"])

# Showing forks separately
st.markdown("**Total Forks by Language**")
st.bar_chart(language_summary["forks"])

# Compare the most popular repositories
st.divider()
st.subheader("Leading Repositories")

top_stars = (
    filtered_df.nlargest(10, "stars")
    .sort_values("stars")
    .set_index("full_name")[["stars"]]
)

top_forks = (
    filtered_df.nlargest(10, "fork_count")
    .sort_values("fork_count")
    .set_index("full_name")[["fork_count"]]
)

left, right = st.columns(2)

with left:
    st.markdown("**Top 10 by Stars**")
    st.bar_chart(top_stars, horizontal=True)

with right:
    st.markdown("**Top 10 by Forks**")
    st.bar_chart(top_forks, horizontal=True)

st.caption("Charts are based on the available GitHub repository records.")

st.divider()

st.subheader("Repository Explorer")
st.caption(
    "Explore individual repositories matching your selected filters."
)
repository_view = (
    filtered_df[
        ["full_name", "language", "stars", "fork_count"]
    ]
    .fillna({"language": "Unknown"})
    .sort_values("stars", ascending=False)
    .rename(columns={
        "full_name": "Repository",
        "language": "Programming Language",
        "stars": "Stars",
        "fork_count": "Forks"
    })
    .reset_index(drop=True)
)
st.dataframe(
    repository_view,
    use_container_width=True,
    hide_index=True
)
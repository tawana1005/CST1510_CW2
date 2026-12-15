"""
pages/5_Ask_AI.py - Week 12: chat with an AI about your data.
"""

import os

import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Ask AI", layout="wide")
require_login()


def find_api_key():
    """Look in an environment variable first, then in .streamlit/secrets.toml."""
    key = os.environ.get("AI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["AI_API_KEY"]
    except Exception:          # no secrets file, or no such key
        return None


st.title("Smart AI Assistant")
st.caption(f"Provider: {AI_PROVIDER}")
st.markdown(
    """
    An intelligent research companion.

    Explore GitHub repository data, observe and summarise data.

    Understand trends and get insights through conversation.
    """
)
st.divider()

api_key = find_api_key()
if not api_key:
    st.info(
        "This page needs an API key.\n\n"
        "1. Get a free key at console.groq.com (or use an OpenAI key).\n"
        "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
        "3. Paste your key in it, then restart the app."
    )
    st.stop()

conn = connect_database()
df = get_all_records(conn)
conn.close()
if df.empty:
    st.info("The database is empty. Run `python load_data.py` first.")
    st.stop()

if "chat" not in st.session_state:
    st.session_state["chat"] = []

# Show a welcome screen when there is no conversation yet
suggested_question = None

if not st.session_state["chat"]:

    st.markdown(
        """
        <div style="text-align:center; padding:25px 10px 15px 10px;">
            <h2>What would you like to discover?</h2>
            <p style="color:grey;">
                Ask questions, explore repository records
                and have conversations on the app's function.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### Suggested questions")

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.markdown("📊 **Explore the dataset**")
            st.caption("Understand deeper what the app does and the role of AI in it.")
            if st.button("Explore dataset", key="suggest_overview",
                         use_container_width=True):
                st.session_state["pending_question"] = (
                    "Explain what the app does and your role."
                )
        with st.container(border=True):
            st.markdown("🔎 **Understand the data**")
            st.caption("Find out what information the dataset contains.")
            if st.button("Understand the data", key="suggest_fields",
                         use_container_width=True):
                st.session_state["pending_question"] = (
                    "Give me a summary of the available dataset."
                )

    with col2:
        with st.container(border=True):
            st.markdown("📈 **Discover patterns**")
            st.caption("Explore trends and frequently occurring values.")
            if st.button("Discover patterns", key="suggest_patterns",
                         use_container_width=True):
                st.session_state["pending_question"] = (
                    "What are the most common trends or patterns and languages?"
                )
        with st.container(border=True):
            st.markdown("💡 **Generate insights**")
            st.caption("Find useful observations from the available records.")
            if st.button("Generate insights", key="suggest_insights",
                         use_container_width=True):
                st.session_state["pending_question"] = (
                    "What is your observation on the available dataset?"
                )

for message in st.session_state["chat"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("Ask a question about the data")

# Checking if the user selected a suggested question
if st.session_state.get("pending_question"):
    question = st.session_state.pop("pending_question")
if question:
    with st.chat_message("user"):
        st.write(question)
    with st.spinner("Thinking..."):
        answer = ask_ai(question, df, api_key, st.session_state["chat"])
    with st.chat_message("assistant"):
        st.write(answer)
    st.session_state["chat"] += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]

if st.session_state["chat"] and st.button("Clear chat"):
    st.session_state["chat"] = []
    st.rerun()
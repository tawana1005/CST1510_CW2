import streamlit as st

from pathlib import Path

def app_styles():
    """Load the shared application stylesheet."""
    css_path = (
        Path(__file__).resolve().parent.parent
        / ".streamlit"
        / "style.css"
    )

    if css_path.is_file():
        with open(css_path, encoding="utf-8") as file:
            st.markdown(
                f"<style>{file.read()}</style>",
                unsafe_allow_html=True
            )

def floating_ai_button():
    """Displaying a floating button which will open the AI chat page"""
    if not st.session_state.get("logged_in", False):
        return

    st.markdown(
        """
        <style>
        .st-key-floating_ai_button {
            position: fixed;
            bottom: 25px;
            right: 25px;
            z-index: 9999;
        }

        .st-key-floating_ai_button button {
            width: 58px;
            height: 58px;
            border-radius: 50%;
            background-color: #6C5145;
            color: white;
            border: none;
            font-size: 23px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.25);
        }

        .st-key-floating_ai_button button:hover {
            background-color: #806454;
            color: white;
            transform: translateY(-3px);
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    if st.button(
        "🤖",
        key="floating_ai_button",
        help="Open Intelligence Assistant"
    ):
        st.switch_page("pages/5_Ask_AI.py")
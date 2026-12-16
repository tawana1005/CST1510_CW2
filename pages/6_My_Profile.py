
import base64
import streamlit as st

from app_model.session import require_login
from app_model.db import connect_database
from app_model.users import get_profile_picture, update_profile_picture
from app_model.ui import floating_ai_button

require_login()
floating_ai_button()

username = st.session_state["username"]
role = st.session_state.get("role", "user")

conn = connect_database()

# Retrieve the saved profile picture
profile_picture = get_profile_picture(conn, username)

# Create initials for users without a profile picture
initials = username[:2].upper()

st.title("My Profile")
st.caption("Manage your account and personal settings.")

# Profile header
col1, col2 = st.columns([1, 4], vertical_alignment="center")

with col1:
    if profile_picture:
        image_base64 = base64.b64encode(profile_picture).decode()
        st.markdown(
            f"""
            <img src="data:image/jpeg;base64,{image_base64}"
            style="width:110px;height:110px;border-radius:50%;
            object-fit:cover;border:3px solid #D4C1A9;">
            """,
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f"""
            <div style="
                width:110px;height:110px;border-radius:50%;
                background:#655044;color:white;
                display:flex;align-items:center;justify-content:center;
                font-size:32px;font-weight:bold;
                border:3px solid #D4C1A9;">
                {initials}
            </div>
            """,
            unsafe_allow_html=True
        )

with col2:
    st.subheader(username)
    st.caption(f"{role.title()} account")
    st.caption("CST1510 - Data and AI Application, Intelligence Workspacee")

st.divider()

# Account information
st.subheader("Account Information")

info1, info2 = st.columns(2)

with info1:
    st.markdown("**Username**")
    st.write(username)

with info2:
    st.markdown("**Account role**")
    st.write(role.title())

st.divider()

# Profile picture settings
st.subheader("Profile Picture")
st.caption("Personalise your account with a profile photograph.")

uploaded_image = st.file_uploader(
    "Upload a new picture",
    type=["png", "jpg", "jpeg"],
    key="profile_upload"
)

if uploaded_image is not None:
    image_data = uploaded_image.getvalue()

    if len(image_data) > 2 * 1024 * 1024:
        st.error("Image must be smaller than 2 MB.")
    else:
        update_profile_picture(conn, username, image_data)
        st.success("Profile picture updated!")
        st.rerun()

if profile_picture:
    if st.button("Remove profile picture"):
        update_profile_picture(conn, username, None)
        st.success("Profile picture removed.")
        st.rerun()
else:
    st.info("You are currently using your initials as your profile picture.")

conn.close()

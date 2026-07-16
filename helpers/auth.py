import streamlit as st

def get_auth_headers():
    token = st.session_state.get("access_token")
    headers = {"content-type": "application/json"}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    return headers
import streamlit as st
from datetime import datetime, timezone
from jose import jwt

# critério para verificar se usuário esta logado e se o token expirou
def decode_claims(token: str):
    try:
        claims = jwt.get_unverified_claims(token)
        return claims
    except Exception:
        return None

def auth_guard():
    token = st.session_state.get("access_token")
    # print (f"token: {token}")
    if not token:
        st.switch_page("pages/login.py")
        st.stop

    claims = decode_claims(token)

    if not claims or "exp" not in claims:
        st.session_state.clear()
        st.switch_page("pages/login.py")
        st.stop()

    exp_timestamp = claims["exp"]
    dataAtual = datetime.now(timezone.utc).timestamp()

    # token expirou
    if exp_timestamp < dataAtual:
        st.session_state.clear()
        st.switch_page("pages/login.py")
        st.stop()

    return claims
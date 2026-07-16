import json
import requests
import streamlit as st

def message_error(error: requests.exceptions.HTTPError) -> str:
    response = requests.Response = error.response
    status = response.status_code

    try:
        data = response.json()
    except Exception:
        return f"Erro inesperado do servidor ({status})"
    
    if isinstance(data.get("detail"), str):
        return f"{data['detail']} ({status})"
    
    if isinstance(data.get("detail"), list):
        mensagens = []
        for err in data["detail"]:
            msg = err.get("msg") + "\n" or f"Erro inesperado(1) {status}\n"
            mensagens.append(msg)
        txt = "\n".join(mensagens)
        return f"{txt} ({status})"
    
    return f"Erro inesperado(2) {status}\n"
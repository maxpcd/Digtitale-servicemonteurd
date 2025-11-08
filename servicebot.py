# -*- coding: utf-8 -*-
"""
Created on Fri Nov  7 19:28:57 2025

@author: maxac
"""

import streamlit as st
import requests
import json
from pathlib import Path

# ---------- CONFIG ----------
st.set_page_config(page_title="Dormac Digitale Monteur (Demo)", page_icon="🧰", layout="wide")

# ---------- CHECK LOGO PATH ----------
LOGO_FILENAME = "dormac_logo.png"
if not Path(LOGO_FILENAME).exists():
    st.error(f"Logo niet gevonden: '{LOGO_FILENAME}'. Zorg dat het bestand in dezelfde map staat als dit script.")
    st.stop()

# ---------- STYLING ----------
st.markdown(
    """
    <style>
    /* Achtergrond en basis */
    .stApp {
        background-color: #f7f9fb;
    }

    /* Chat bubbles */
    .chat-bubble-user {
        background-color: #e6f2ff;
        color: #003366;
        padding: 0.8em 1em;
        border-radius: 12px;
        margin: 8px 0;
        max-width: 80%;
        border: 1px solid #b3d1ff;
    }
    .chat-bubble-assistant {
        background-color: #ffffff;
        color: #000;
        padding: 0.8em 1em;
        border-radius: 12px;
        margin: 8px 0;
        max-width: 80%;
        border: 1px solid #E0E0E0;
    }

    /* Header spacing */
    .header-row {
        margin-bottom: 18px;
        align-items: center;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- HEADER: three columns (logo left, title center, spacer right) ----------
col_left, col_center, col_right = st.columns([1, 3, 1])  # verhouding bepaalt het midden

with col_left:
    # Logo linksboven
    st.image(LOGO_FILENAME, width=240)

with col_center:
    # Titel en subtitel precies gecentreerd
    st.markdown(
        "<div style='text-align:center; line-height:1.05; margin-top:6px;'>"
        "<h1 style='color:#002B5C; margin-bottom:6px;'>Digitale Service Monteur (Demo)</h1>"
        "<p style='color:gray; margin-top:0;'>Jouw assistent bij onderhoudsvragen</p>"
        "</div>",
        unsafe_allow_html=True,
    )

with col_right:
    # Leeg of toekomstige buttons/controls
    st.write("")

st.markdown("---")

# ---------- SESSION STATE ----------
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# ---------- SHOW CHAT HISTORY ----------
for msg in st.session_state.messages:
    bubble_class = "chat-bubble-user" if msg["role"] == "user" else "chat-bubble-assistant"
    # user messages appear aligned right visually because of color; HTML alignment handled by CSS container
    st.markdown(f"<div class='{bubble_class}'>{msg['content']}</div>", unsafe_allow_html=True)

# ---------- USER INPUT ----------
if prompt := st.chat_input("Typ hier je vraag..."):
    # Voeg gebruiker toe aan chatgeschiedenis en toon meteen
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.markdown(f"<div class='chat-bubble-user'>{prompt}</div>", unsafe_allow_html=True)

    # Roep lokaal Ollama-model aan (streaming)
    with st.spinner("De Digitale Monteur is aan het nadenken..."):
        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={"model": "llama3", "prompt": prompt},
                stream=True,
                timeout=120,
            )
        except requests.exceptions.RequestException as e:
            st.error(f"Kan geen verbinding maken met het lokale model: {e}")
            response = None

        placeholder = st.empty()
        answer = ""

        if response is not None:
            for line in response.iter_lines():
                if line:
                    # Ollama stream geeft (meestal) JSON-encoded lijnen; parse defensief
                    try:
                        data = json.loads(line.decode("utf-8"))
                        # typical field 'response' contains incremental text
                        if "response" in data and data["response"]:
                            answer += data["response"]
                            placeholder.markdown(f"<div class='chat-bubble-assistant'>{answer}</div>", unsafe_allow_html=True)
                    except json.JSONDecodeError:
                        # fallback: decode raw text chunk
                        try:
                            chunk = line.decode("utf-8")
                            answer += chunk
                            placeholder.markdown(f"<div class='chat-bubble-assistant'>{answer}</div>", unsafe_allow_html=True)
                        except Exception:
                            continue

    # Sla het uiteindelijke antwoord op in sessie
    st.session_state.messages.append({"role": "assistant", "content": answer})








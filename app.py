import streamlit as st
from rag import get_response
from gtts import gTTS
import os

st.set_page_config(
    page_title="E-Governance Helpdesk",
    page_icon="🏛️",
    layout="wide"
)

with open("styles/style.css") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

st.markdown("""
<h1>
🏛️ E-Governance AI Helpdesk
</h1>

<h4 style='text-align:center;color:#d1d5db;'>
Helping Senior Citizens Access Government Services Easily
</h4>
""", unsafe_allow_html=True)
language = st.selectbox(
    "Select Language",
    ["English", "Kannada", "Hindi", "Tamil"]
)
if st.button("🗑️ Clear Chat History"):
    st.session_state.messages = []
    st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

query = st.chat_input("Ask your question")

if query:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": query
        }
    )

    with st.chat_message("user"):
        st.write(query)

    response = get_response(query, language)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": response
        }
    )

    with st.chat_message("assistant"):
        st.write(response)

        tts = gTTS(text=response, lang="en")

        tts.save("response.mp3")

        audio_file = open("response.mp3", "rb")

        st.audio(audio_file.read())
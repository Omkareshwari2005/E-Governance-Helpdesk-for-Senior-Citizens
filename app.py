import streamlit as st
from rag import get_response
from gtts import gTTS
from deep_translator import GoogleTranslator
from streamlit_mic_recorder import mic_recorder
import speech_recognition as sr
from pydub import AudioSegment
import tempfile
import base64
import os

# PAGE CONFIG
st.set_page_config(
    page_title="E-Governance AI Helpdesk",
    page_icon="🏛️",
    layout="wide"
)

# DARK MODE STATE
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

# CHAT HISTORY
if "messages" not in st.session_state:
    st.session_state.messages = []

# LOAD CSS FILE
with open("styles/style.css") as f:
    css = f.read()

# APPLY DARK / LIGHT MODE
if st.session_state.dark_mode:

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )

else:

    st.markdown("""
    <style>

    .stApp {
        background: linear-gradient(
            135deg,
            #eef2ff,
            #dbeafe,
            #ede9fe
        );
        color: #111827;
    }

    section[data-testid="stSidebar"] {
        background: rgba(255,255,255,0.85);
        backdrop-filter: blur(12px);
        border-right: 1px solid rgba(0,0,0,0.08);
    }

    .main-header {
        background: rgba(255,255,255,0.75);
        backdrop-filter: blur(14px);
        padding: 30px;
        border-radius: 24px;
        text-align: center;
        color: #111827;
        margin-bottom: 25px;
        box-shadow: 0 8px 24px rgba(0,0,0,0.08);
    }

    .main-header h1 {
        font-size: 52px;
        font-weight: 800;
        margin-bottom: 10px;
    }

    .main-header p {
        font-size: 22px;
        color: #374151;
    }

    .user-message {
        background: linear-gradient(
            90deg,
            #ff5f6d,
            #ffc371
        );
        padding: 14px 20px;
        border-radius: 18px;
        color: white;
        margin: 12px 0;
        width: fit-content;
        max-width: 70%;
        margin-left: auto;
        font-weight: 600;
        box-shadow: 0 4px 12px rgba(0,0,0,0.12);
        word-wrap: break-word;
    }

    .bot-message {
        background: rgba(255,255,255,0.9);
        padding: 20px;
        border-radius: 18px;
        color: #111827;
        margin: 12px 0;
        width: fit-content;
        max-width: 85%;
        box-shadow: 0 8px 18px rgba(0,0,0,0.08);
        border: 1px solid rgba(255,255,255,0.5);
        word-wrap: break-word;
    }

    .typing-box {
        background: rgba(255,255,255,0.8);
        padding: 14px 18px;
        border-radius: 14px;
        width: fit-content;
        color: #111827;
        margin-top: 10px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
    }

    .stButton button {
        width: 100%;
        border-radius: 14px;
        padding: 12px;
        border: none;
        font-weight: 600;
        background: linear-gradient(
            90deg,
            #ff5f6d,
            #ffc371
        );
        color: white;
        transition: 0.3s;
    }

    .stButton button:hover {
        transform: scale(1.02);
        opacity: 0.95;
    }

    .stChatInput input {
        border-radius: 14px !important;
        border: 2px solid #c7d2fe !important;
        padding: 14px !important;
        background: white !important;
        color: black !important;
    }

    .stSelectbox div[data-baseweb="select"] {
        background: white !important;
        border-radius: 12px !important;
        color: black !important;
    }

    </style>
    """, unsafe_allow_html=True)

# HEADER
st.markdown("""
<div class="main-header">
    <h1>🏛️ E-Governance AI Helpdesk</h1>
    <p>AI Assistant for Senior Citizens</p>
</div>
""", unsafe_allow_html=True)

# SIDEBAR
with st.sidebar:

    st.markdown("## 💡 Accessibility Options")

    language = st.selectbox(
        "🌍 Select Language",
        [
            "English",
            "Hindi",
            "Kannada",
            "Tamil",
            "Telugu"
        ]
    )

    auto_voice = st.toggle(
        "🔊 Auto Play Voice",
        value=True
    )

    dark_toggle = st.toggle(
        "🌙 Dark Mode",
        value=st.session_state.dark_mode
    )

    st.session_state.dark_mode = dark_toggle

    st.markdown("---")

    st.markdown("## 🎤 Voice Assistant")

    voice = mic_recorder(
        start_prompt="🎙️ Speak Your Question",
        stop_prompt="⏹️ Stop Recording",
        just_once=True,
        use_container_width=True
    )

    st.markdown("---")

    if st.button("🗑️ Delete Chat History"):

        st.session_state.messages = []
        st.rerun()

# DISPLAY CHAT HISTORY
for msg in st.session_state.messages:

    if msg["role"] == "user":

        st.markdown(
            f"""
            <div class="user-message">
                🧑 {msg["content"]}
            </div>
            """,
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            f"""
            <div class="bot-message">
                🤖 {msg["content"]}
            </div>
            """,
            unsafe_allow_html=True
        )

# CHAT INPUT
query = st.chat_input(
    "Ask your question here..."
)

# VOICE INPUT
if voice:

    try:

        recognizer = sr.Recognizer()

        audio_bytes = voice["bytes"]

        # SAVE WEBM
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".webm"
        ) as temp_webm:

            temp_webm.write(audio_bytes)
            webm_path = temp_webm.name

        # CONVERT TO WAV
        wav_path = webm_path.replace(
            ".webm",
            ".wav"
        )

        audio = AudioSegment.from_file(
            webm_path,
            format="webm"
        )

        audio.export(
            wav_path,
            format="wav"
        )

        # READ WAV
        with sr.AudioFile(wav_path) as source:

            audio_data = recognizer.record(source)

            query = recognizer.recognize_google(
                audio_data
            )

        st.success(
            f"🎤 You said: {query}"
        )

        # DELETE TEMP FILES
        os.remove(webm_path)
        os.remove(wav_path)

    except Exception as e:

        st.error(
            f"Voice recognition failed: {e}"
        )

# PROCESS QUERY
if query:

    # SAVE USER MESSAGE
    st.session_state.messages.append(
        {
            "role": "user",
            "content": query
        }
    )

    # DISPLAY USER MESSAGE
    st.markdown(
        f"""
        <div class="user-message">
            🧑 {query}
        </div>
        """,
        unsafe_allow_html=True
    )

    # TYPING EFFECT
    typing_placeholder = st.empty()

    typing_placeholder.markdown(
        """
        <div class="typing-box">
            🤖 AI is typing...
        </div>
        """,
        unsafe_allow_html=True
    )

    # GET AI RESPONSE
    response = get_response(query)

    # TRANSLATE RESPONSE
    lang_map = {
        "English": "en",
        "Hindi": "hi",
        "Kannada": "kn",
        "Tamil": "ta",
        "Telugu": "te"
    }

    selected_lang = lang_map[language]

    if language != "English":

        try:

            response = GoogleTranslator(
                source='auto',
                target=selected_lang
            ).translate(response)

        except:
            pass

    # REMOVE TYPING
    typing_placeholder.empty()

    # SAVE AI RESPONSE
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": response
        }
    )

    # DISPLAY AI RESPONSE
    st.markdown(
        f"""
        <div class="bot-message">
            🤖 {response}
        </div>
        """,
        unsafe_allow_html=True
    )

    # TEXT TO SPEECH
    try:

        tts = gTTS(
            text=response,
            lang=selected_lang
        )

        tts.save("response.mp3")

        audio_file = open(
            "response.mp3",
            "rb"
        )

        audio_bytes = audio_file.read()

        audio_base64 = base64.b64encode(
            audio_bytes
        ).decode()

        # AUTO PLAY
        if auto_voice:

            audio_html = f"""
            <audio autoplay controls>
                <source
                src="data:audio/mp3;base64,{audio_base64}"
                type="audio/mp3">
            </audio>
            """

            st.markdown(
                audio_html,
                unsafe_allow_html=True
            )

        else:

            st.audio(audio_bytes)

    except Exception as e:

        st.warning(
            f"Voice generation failed: {e}"
        )
import streamlit as st
from rag import get_response
from gtts import gTTS
from deep_translator import GoogleTranslator
from streamlit_mic_recorder import mic_recorder
import base64

# PAGE CONFIG
st.set_page_config(
    page_title="E-Governance AI Helpdesk",
    page_icon="🏛️",
    layout="wide"
)

# LOAD CSS
with open("styles/style.css") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

# HEADER
st.markdown("""
<div class="main-header">
    <h1>🏛️ E-Governance AI Helpdesk</h1>
    <p>
        AI Assistant for Senior Citizens
    </p>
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

    st.markdown("---")

    st.markdown("### 🎤 Voice Input")

    voice = mic_recorder(
        start_prompt="🎙️ Start Recording",
        stop_prompt="⏹️ Stop Recording",
        just_once=True,
        use_container_width=True
    )

    st.markdown("---")

    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# CHAT HISTORY
if "messages" not in st.session_state:
    st.session_state.messages = []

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

# USER INPUT
query = st.chat_input(
    "Type your question here..."
)

# VOICE PLACEHOLDER
if voice:
    query = "Voice input received"

# PROCESS QUERY
if query:

    # ADD USER MESSAGE
    st.session_state.messages.append(
        {
            "role": "user",
            "content": query
        }
    )

    st.markdown(
        f"""
        <div class="user-message">
            🧑 {query}
        </div>
        """,
        unsafe_allow_html=True
    )

    # TYPING ANIMATION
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

    # TRANSLATION
    if language != "English":

        lang_map = {
            "Hindi": "hi",
            "Kannada": "kn",
            "Tamil": "ta",
            "Telugu": "te"
        }

        try:
            response = GoogleTranslator(
                source='auto',
                target=lang_map[language]
            ).translate(response)

        except:
            pass

    # REMOVE TYPING
    typing_placeholder.empty()

    # SAVE RESPONSE
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": response
        }
    )

    # DISPLAY RESPONSE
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
            lang='en'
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

        # AUTO PLAY AUDIO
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

    except:
        st.warning(
            "Voice generation failed"
        )
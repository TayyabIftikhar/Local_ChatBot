import streamlit as st
import os
import time

st.set_page_config(page_title="NUST HELP BOT", page_icon="nust_logo.png", layout="centered")

# -------------------- STYLING --------------------
st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Poppins', sans-serif;
}

/* Background */
.stApp {
    background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
}

/* Main container */
.main-container {
    background: rgba(255, 255, 255, 0.08);
    padding: 2rem;
    border-radius: 20px;
    backdrop-filter: blur(12px);
    box-shadow: 0 8px 30px rgba(0,0,0,0.3);
}

/* Header */
.header {
    text-align: center;
    color: white;
    font-size: 2.4rem;
    font-weight: 600;
    margin-bottom: 10px;
}

/* Chat bubble (bot) */
.bot-bubble {
    background: #ffffff;
    padding: 12px 16px;
    border-radius: 15px;
    margin: 10px 0;
    width: fit-content;
    max-width: 80%;
    box-shadow: 0 2px 10px rgba(0,0,0,0.15);
    color: black;
}

/* Chat bubble (user) */
.user-bubble {
    background: #074880;
    color: white;
    padding: 12px 16px;
    border-radius: 15px;
    margin: 10px 0;
    margin-left: auto;
    width: fit-content;
    max-width: 80%;
    box-shadow: 0 2px 10px rgba(0,0,0,0.2);
}

/* Input box */
.stTextInput>div>div>input {
    border-radius: 12px;
    padding: 10px;
    border: none;
}

/* Send button */
.stButton>button {
    background: linear-gradient(135deg, #074880, #0a66c2);
    color: white;
    border-radius: 10px;
    padding: 10px 18px;
    font-weight: 500;
    transition: 0.3s;
}

.stButton>button:hover {
    transform: scale(1.05);
    background: linear-gradient(135deg, #0a66c2, #074880);
}

/* Footer */
.footer {
    text-align: center;
    color: #ccc;
    font-size: 0.9rem;
    margin-top: 30px;
}

</style>
""", unsafe_allow_html=True)

# -------------------- HEADER --------------------
col1, col2, col3 = st.columns([2.4,2,1])
with col2:
    st.image("nust_logo.png", width=80)

st.markdown("<div class='header'>NUST Help Bot</div>", unsafe_allow_html=True)

# -------------------- DATA --------------------
def get_data_folders(path="data"):
    try:
        return [name for name in os.listdir(path) if os.path.isdir(os.path.join(path, name))]
    except Exception:
        return []

data_folders = get_data_folders("data")

def to_option(name):
    return name.replace('_', ' ')

options = [to_option(name) for name in data_folders]

selected_bot = options[0] if options else None
selected_ship = "NUST"

from db_utils import get_or_build_bot_db_path
from query_data import query_rag

# -------------------- SESSION STATE --------------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# -------------------- CHAT DISPLAY --------------------
st.markdown("<div class='main-container'>", unsafe_allow_html=True)

for chat in st.session_state.chat_history:
    if chat["role"] == "user":
        st.markdown(f"<div class='user-bubble'>{chat['content']}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='bot-bubble'>{chat['content']}</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# -------------------- INPUT AREA --------------------
col1, col2 = st.columns([5,1])

with col1:
    user_input = st.text_input(
        "",
        placeholder="Ask anything about NUST...",
        key="input",
        label_visibility="collapsed"
    )

with col2:
    send_clicked = st.button("➤")

# -------------------- LOGIC (UNCHANGED, WITHOUT LOGGING) --------------------
if send_clicked and user_input.strip():
    folder_map = {to_option(name): name for name in data_folders}
    folder_name = folder_map.get(selected_bot)

    # Add user message
    st.session_state.chat_history.append({"role": "user", "content": user_input})

    if folder_name:
        with st.spinner("Thinking..."):
            db_path = get_or_build_bot_db_path(folder_name)

            start_time = time.time()
            answer = query_rag(user_input, db_path)
            end_time = time.time()


        # Add bot reply
        st.session_state.chat_history.append({"role": "bot", "content": answer})
    else:
        st.session_state.chat_history.append({"role": "bot", "content": "Could not find selected bot's folder."})

    st.rerun()

# -------------------- FOOTER --------------------
st.markdown("""
<div class='footer'>
    Alpha Version • Developed at <b>HPC Lab, NUST-SEECS</b>
</div>
""", unsafe_allow_html=True)
import streamlit as st
from db_utils import (
    get_categories,
    get_category_files,
    get_or_build_bot_db_path
)
from query_data import query_rag


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="NUST Help Bot",
    page_icon="nust_logo.png",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CSS
# ============================================================

st.markdown("""
<style>

/* =========================================================
   MAIN APP
   ========================================================= */

.stApp {
    background: #0f1724;
    color: #E5E7EB;
}

/* Main content width */
.block-container {
    max-width: 920px;
    padding-top: 1.25rem;
    padding-bottom: 140px;
}


/* =========================================================
   SIDEBAR
   ========================================================= */

section[data-testid="stSidebar"] {
    background: #0b1321;
    border-right: 1px solid #263247;
}

section[data-testid="stSidebar"] > div {
    padding-top: 1.5rem;
}


/* Sidebar title */

.sidebar-title {
    color: #F3F4F6;
    font-size: 1.25rem;
    font-weight: 700;
    margin-bottom: 3px;
}

.sidebar-subtitle {
    color: #7F8CA5;
    font-size: 0.78rem;
    margin-bottom: 25px;
}


/* Sidebar labels */

.sidebar-label {
    color: #9AA7BC;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.7px;
    margin-top: 20px;
    margin-bottom: 7px;
}


/* Sidebar select boxes */

section[data-testid="stSidebar"]
div[data-baseweb="select"] > div {
    background-color: #151E2E;
    border: 1px solid #2B3950;
    border-radius: 10px;
}

section[data-testid="stSidebar"]
div[data-baseweb="select"] span {
    color: #E5E7EB;
}


/* Sidebar multiselect */

section[data-testid="stSidebar"]
div[data-baseweb="select"] {
    background-color: #151E2E;
    border-radius: 10px;
}


/* Sidebar button */

section[data-testid="stSidebar"] .stButton button {
    width: 100%;
    background-color: #151E2E;
    color: #D1D5DB;
    border: 1px solid #2B3950;
    border-radius: 10px;
    min-height: 42px;
}

section[data-testid="stSidebar"] .stButton button:hover {
    background-color: #1C2940;
    border-color: #426184;
    color: white;
}


/* =========================================================
   TOP HEADER
   ========================================================= */

.chat-header {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 8px 0 17px 0;
    border-bottom: 1px solid #263247;
    margin-bottom: 10px;
}

.chat-header-title {
    color: #F3F4F6;
    font-size: 1.05rem;
    font-weight: 700;
}

.chat-header-subtitle {
    color: #7F8CA5;
    font-size: 0.72rem;
    margin-top: 2px;
}

.online-dot {
    color: #4ADE80;
}


/* =========================================================
   WELCOME AREA
   ========================================================= */

.welcome {
    text-align: center;
    padding: clamp(65px, 13vh, 120px) 12px 25px;
}

.welcome-icon {
    font-size: 42px;
    margin-bottom: 15px;
}

.welcome-title {
    color: #E8EDF7;
    font-size: clamp(1.65rem, 4vw, 2.1rem);
    font-weight: 700;
    letter-spacing: -0.7px;
    margin-bottom: 12px;
}

.welcome-text {
    color: #8996AE;
    font-size: 0.92rem;
    line-height: 1.6;
    max-width: 650px;
    margin: auto;
}


/* =========================================================
   SUGGESTIONS
   ========================================================= */

.suggestion-container {
    display: flex;
    justify-content: center;
    gap: 9px;
    flex-wrap: wrap;
    margin-top: 25px;
}

.suggestion {
    background-color: #151E2E;
    border: 1px solid #303D54;
    color: #A4B0C5;
    border-radius: 20px;
    padding: 8px 14px;
    font-size: 0.78rem;
}

.suggestion:first-child {
    border-color: #3b82a0;
    color: #b9e5ef;
}


/* =========================================================
   STREAMLIT CHAT
   ========================================================= */

div[data-testid="stChatMessage"] {
    background-color: transparent;
    padding-top: 8px;
    padding-bottom: 8px;
}


/* Chat message text */

div[data-testid="stChatMessage"] p {
    color: #E5E7EB;
    font-size: 0.94rem;
    line-height: 1.65;
}


/* Assistant message bubble */

div[data-testid="stChatMessageContent"] {
    background-color: #182235;
    border: 1px solid #28364D;
    border-radius: 15px;
    padding: 4px 14px;
}


/* =========================================================
   CHAT INPUT
   ========================================================= */

div[data-testid="stChatInput"] {
    width: 100%;
}

div[data-testid="stChatInput"] > div {
    background-color: #151E2E;
    border: 1px solid #34435D;
    border-radius: 22px;
    box-shadow: 0 8px 30px rgba(0,0,0,0.35);
    padding: 5px;
}

div[data-testid="stChatInput"] textarea {
    background-color: transparent !important;
    color: #E5E7EB !important;
    border: none !important;
    font-size: 0.95rem !important;
}

div[data-testid="stChatInput"] textarea::placeholder {
    color: #7D8BA5 !important;
}

div[data-testid="stChatInput"] textarea:focus {
    box-shadow: none !important;
}


/* =========================================================
   FOOTER
   ========================================================= */

.footer {
    text-align: center;
    color: #66738B;
    font-size: 0.7rem;
    margin-top: 35px;
    padding-bottom: 15px;
}

@media (max-width: 640px) {
    .block-container {
        padding: 0.75rem 0.85rem 120px;
    }

    .chat-header {
        margin-bottom: 0;
    }

    .welcome-text {
        font-size: 0.85rem;
    }
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        '<div class="sidebar-title">NUST Help Bot</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-subtitle">Knowledge Base Settings</div>',
        unsafe_allow_html=True
    )


    # --------------------------------------------------------
    # UNIVERSITY
    # --------------------------------------------------------

    st.markdown(
        '<div class="sidebar-label">University</div>',
        unsafe_allow_html=True
    )

    selected_university = st.selectbox(
        "University",
        ["NUST"],
        key="university_select",
        label_visibility="collapsed"
    )


    # --------------------------------------------------------
    # KNOWLEDGE BASE
    # --------------------------------------------------------

    st.markdown(
        '<div class="sidebar-label">Knowledge Base</div>',
        unsafe_allow_html=True
    )

    categories = get_categories()

    selected_category = st.selectbox(
        "Knowledge Base",
        categories,
        key="category_select",
        label_visibility="collapsed"
    )


    # --------------------------------------------------------
    # HANDBOOK FILES
    # --------------------------------------------------------

    is_handbook = selected_category in {
        "MBBS",
        "UG",
        "PG"
    }

    selected_files = None

    if is_handbook:

        st.markdown(
            '<div class="sidebar-label">Handbook Files</div>',
            unsafe_allow_html=True
        )

        available_files = get_category_files(
            selected_category
        )

        selected_files = st.multiselect(
            "Handbook Files",
            available_files,
            default=available_files,
            key=f"handbook_files_{selected_category}",
            label_visibility="collapsed"
        )


    # --------------------------------------------------------
    # DIVIDER
    # --------------------------------------------------------

    st.markdown(
        "<hr style='border:0;border-top:1px solid #263247;'>",
        unsafe_allow_html=True
    )


    # --------------------------------------------------------
    # CLEAR CHAT
    # --------------------------------------------------------

    if st.button(
        "🗑️  Clear conversation",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.rerun()


    # --------------------------------------------------------
    # SIDEBAR FOOTER
    # --------------------------------------------------------

    st.markdown(
        """
        <div style="
            color:#68758D;
            font-size:0.72rem;
            line-height:1.6;
            margin-top:30px;
        ">
            <b style="color:#9AA7BC;">
                NUST Help Bot
            </b>
            <br>
            Alpha Version
            <br><br>
            Developed at HPC Lab,
            <br>
            NUST-SEECS
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# TOP HEADER
# ============================================================

header_col1, header_col2 = st.columns(
    [1, 15],
    vertical_alignment="center"
)

with header_col1:

    st.image(
        "nust_logo.png",
        width=42
    )

with header_col2:

    st.markdown(
        """
<div class="chat-header">
    <div>
        <div class="chat-header-title">NUST Help Bot</div>
        <div class="chat-header-subtitle">
            <span class="online-dot">●</span>
            Online · NUST Knowledge Assistant
        </div>
    </div>
</div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# WELCOME SCREEN
# ============================================================

if not st.session_state.messages:

    st.markdown(
        """
<div class="welcome">
    <div class="welcome-icon">🤖</div>
    <div class="welcome-title">How can I help you today?</div>
    <div class="welcome-text">
        Ask questions about NUST admissions, academic programs,
        policies, handbooks, or other information available
        in the selected knowledge base.
    </div>

</div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
<div class="suggestion-container">
    <div class="suggestion">🎓 Admissions information</div>
    <div class="suggestion">📚 Academic programs</div>
    <div class="suggestion">📋 University policies</div>
    <div class="suggestion">❓ Ask about NUST</div>
</div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# DISPLAY PREVIOUS MESSAGES
# ============================================================

for message in st.session_state.messages:

    avatar = "👤" if message["role"] == "user" else "🤖"

    with st.chat_message(
        message["role"],
        avatar=avatar
    ):
        st.markdown(message["content"])


# ============================================================
# CHAT INPUT
# ============================================================

user_input = st.chat_input(
    "Message NUST Help Bot..."
)


# ============================================================
# PROCESS USER MESSAGE
# ============================================================

if user_input:

    user_input = user_input.strip()

    if not user_input:
        st.stop()


    # --------------------------------------------------------
    # SAVE USER MESSAGE
    # --------------------------------------------------------

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })


    # --------------------------------------------------------
    # DISPLAY USER MESSAGE
    # --------------------------------------------------------

    with st.chat_message(
        "user",
        avatar="👤"
    ):
        st.markdown(user_input)


    # --------------------------------------------------------
    # VALIDATION
    # --------------------------------------------------------

    if not selected_category:

        answer = (
            "Please select a knowledge base "
            "from the sidebar first."
        )

    elif is_handbook and not selected_files:

        answer = (
            "Please select at least one handbook "
            "file before asking a question."
        )

    else:

        # ----------------------------------------------------
        # LOAD DATABASE
        # ----------------------------------------------------

        with st.chat_message(
            "assistant",
            avatar="🤖"
        ):

            with st.spinner(
                "NUST Help Bot is thinking..."
            ):

                try:
                    db_path = get_or_build_bot_db_path(
                        selected_category
                    )

                    answer = query_rag(
                        user_input,
                        db_path,
                        source_files=selected_files,
                        include_references=is_handbook
                    )
                except Exception as error:
                    answer = (
                        "I couldn't search the selected knowledge base. "
                        "Please check that the local AI service is running "
                        "and try again.\n\n"
                        f"Details: `{error}`"
                    )

            st.markdown(answer)


    # --------------------------------------------------------
    # SAVE ASSISTANT RESPONSE
    # --------------------------------------------------------

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })


    # --------------------------------------------------------
    # REFRESH
    # --------------------------------------------------------

    st.rerun()


# ============================================================
# FOOTER
# ============================================================

if st.session_state.messages:

    st.markdown(
        """
<div class="footer">
    NUST Help Bot · Alpha Version ·
    Developed at HPC Lab, NUST-SEECS
</div>
        """,
        unsafe_allow_html=True
    )
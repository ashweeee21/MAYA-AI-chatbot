"""
MAYA AI Chatbot

Run with: streamlit run app/streamlit_app.py
"""
import sys
import os
import base64
import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chatbot_inference import ChatbotEngine

st.set_page_config(
    page_title="UNITAR Student Portal",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------- Config: edit these to match your own portal ----------------
UNIVERSITY_NAME = "UNITAR International University"
STUDENT_NAME = "Juseuf Harvey Goon Bin Nazim Goon (MC250937639)"
BOT_NAME = "MAYA - AI Assistant"
BOT_AVATAR_URL = "https://static.wikia.nocookie.net/azumanga/images/3/33/OsakaAnimePNG.png/revision/latest?cb=20260218072149"
COPYRIGHT_TEXT = "Copyright © 2016- 2026 Unitar Capital Sdn. Bhd. (842825-T). All Rights Reserved."

# Option A: paste a direct image URL here (e.g. "https://example.com/photo.jpg").
# Leave as "" to use a local file instead.
HERO_IMAGE_URL = "https://www.unitar.my/wp-content/uploads/2025/01/hero_image_w_gradient_EN_desktop.webp"

# Option B: path to a local image file. Put a .jpg/.png/.webp file in
# app/assets/ and set the filename here (extension is auto-detected).
# Only used if HERO_IMAGE_URL above is empty.
HERO_IMAGE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "hero.jpg")


def get_image_as_base64(path):
    """Reads a local image file and returns a base64 data URI, or None if missing."""
    if not os.path.exists(path):
        return None
    ext = path.rsplit(".", 1)[-1].lower()
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()
    return f"data:image/{mime};base64,{encoded}"


if HERO_IMAGE_URL:
    hero_image_data_uri = HERO_IMAGE_URL
else:
    hero_image_data_uri = get_image_as_base64(HERO_IMAGE_PATH)

# label, background color
NAV_ITEMS = [
    ("UNIEC\nCampus V2", "#1849b4"),
    ("Office 365", "#2ca7d8"),
    ("LRC", "#e8720c"),
    ("UNIECCOLLEGE", "#d94f9b"),
    ("Course\nNetworking", "#b3312c"),
    ("UNIEC Virtual\nExam", "#d94f9b"),
    ("OSC Helpdesk", "#2ca7d8"),
]

# ---------------- Model loading ----------------
@st.cache_resource
def load_bot():
    return ChatbotEngine(model_dir=os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models"
    ))

bot = load_bot()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "👋 Hi there!\n\nMay I know your name?"}
    ]
if "chat_open" not in st.session_state:
    st.session_state.chat_open = False

# ---------------- CSS ----------------
_CHAT_CSS = """
<style>
#MainMenu, header[data-testid="stHeader"], footer {visibility: hidden; height: 0;}
.stApp { background: #eceff2; }
.block-container {padding: 0 !important; max-width: 100% !important;}

/* Neutralize anything on Streamlit's ancestor wrappers that could create a
   new "containing block" (transform/filter/perspective/contain all do this).
   If any ancestor has one of these set, position:fixed on our chat panel
   below would be measured relative to THAT ancestor instead of the
   viewport - which is exactly why the widget can end up rendering in the
   normal document flow ("below the page") instead of floating on top. */
div[data-testid="stAppViewContainer"],
div[data-testid="stMain"],
section.main,
div[data-testid="stMainBlockContainer"],
div[data-testid="stBottomBlockContainer"] {
    transform: none !important;
    filter: none !important;
    perspective: none !important;
    contain: none !important;
}

/* ---- Top navy header ---- */
.portal-header {
    background: #0b2f5e;
    color: white;
    padding: 26px 48px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
}
.portal-header h1 {font-size: 35px; margin: 0; font-weight: 500;}
.portal-header p {margin: 6px 0 0 0; font-size: 20px; opacity: 0.9;}
.portal-logo {
    font-size: 26px; font-weight: 700; letter-spacing: 1px;
    display: flex; align-items: center; gap: 10px;
}
.portal-logo-img {
    height: 80px;
    width: auto;
    object-fit: contain;
    background: transparent;
    display: block;
}

/* ---- Nav pills: kept on a single row like the reference design.
   flex-wrap:nowrap + a horizontal scrollbar as a safety net is much
   closer to the reference image than letting pills wrap onto a second
   line on narrower viewports. ---- */
.nav-row {
    display: flex; gap: 10px; flex-wrap: nowrap;
    justify-content: center;
    padding: 16px 32px; background: white;
    border-bottom: 1px solid #e2e2e2;
    overflow-x: auto;
}
.nav-pill {
    padding: 12px 18px; border-radius: 24px; color: white;
    font-size: 14px; font-weight: 600; text-align: center;
    white-space: pre-line; line-height: 1.25;
    flex: 0 0 auto;
    /* Added: center text both horizontally and vertically */
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 60px; /* Ensures consistent height for all pills */
}

.page-wrap {display: flex; flex-direction: column; min-height: 100vh;}

/* ---- Hero collage ---- */
.hero-wrap {padding: 32px 0 0 0; display: flex; justify-content: center; flex: 1; min-height: 0;}
.hero {
    position: relative;
    width: 100%;
    overflow: hidden;
    background-size: cover;
    background-position: center;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    color: white; text-align: center;
}
.hero .tagline {font-size: 34px; font-weight: 700; letter-spacing: 0.5px;}
.hero .tagline .accent {font-weight: 800;}
.hero .with-line {font-size: 15px; letter-spacing: 6px; margin: 10px 0 18px 0; opacity: 0.9;}
.hero .brand {font-size: 40px; font-weight: 800; letter-spacing: 2px; display:flex; align-items:center; gap:12px;}

/* ---- Footer ---- */
.portal-footer {
    background: #0b2f5e; color: #cfd8e6; font-size: 12px;
    padding: 14px 48px; margin-top: 24px;
}

/* =========================================================================
   Floating MAYA chat widget - popped up bottom-right, docked over the page.

   st.container(..., key="maya_chat") gives the wrapper a stable
   ".st-key-maya_chat" class. That's used as the PRIMARY selector because
   it doesn't depend on internal data-testid names that shift between
   Streamlit versions. The old div[data-testid=...]:has(div.chat-anchor)
   selector is kept as a fallback so this still works on older Streamlit
   releases that don't support container keys.
   ========================================================================= */
div.st-key-maya_chat > div,
div[data-testid="stVerticalBlockBorderWrapper"]:has(div.chat-anchor) {
    position: fixed !important;
    bottom: 24px;
    right: 24px;
    top: auto;
    left: auto;
    width: 380px;
    height: 760px;
    max-height: calc(100vh - 48px);
    background: #d9dde2;
    box-shadow: 0 10px 40px rgba(0,0,0,0.35);
    overflow: hidden;
    z-index: 9999;
    border-radius: 36px;
    border: 8px solid #111417;
    display: flex;
    flex-direction: column;
}

/* Chat container inner wrapper */
div.st-key-maya_chat > div > div {
    display: flex;
    flex-direction: column;
    height: 100%;
}

/* Header bar with centered title */
.chat-header-wrapper {
    background: #0b2f5e;
    border-radius: 28px 28px 0 0;
    padding: 12px 20px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
}

.chat-header-title {
    color: white;
    font-weight: 700;
    font-size: 15px;
    text-align: center;
}

/* STYLING FOR OPTIONS BUTTONS - Using direct element selectors */
div.st-key-maya_chat div[data-testid="stExpander"] button[kind="secondary"] {
    background-color: #0b2f5e !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 8px 16px !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    min-height: 40px !important;
    width: 100% !important;
    box-shadow: 0 2px 4px rgba(0,0,0,0.15) !important;
}

div.st-key-maya_chat div[data-testid="stExpander"] button[kind="secondary"]:hover {
    transform: scale(1.02);
    box-shadow: 0 4px 8px rgba(0,0,0,0.25) !important;
}

/* Specific styling for Clear Conversation button (first button in options) */
div.st-key-maya_chat div[data-testid="stExpander"] div[data-testid="column"]:first-child button {
    background-color: #0b2f5e !important;
    color: white !important;
}

div.st-key-maya_chat div[data-testid="stExpander"] div[data-testid="column"]:first-child button:hover {
    background-color: #1a4a7a !important;
    color: white !important;
}

/* Specific styling for Close Chat button (second button in options) */
div.st-key-maya_chat div[data-testid="stExpander"] div[data-testid="column"]:last-child button {
    background-color: #dc3545 !important;
    color: white !important;
}

div.st-key-maya_chat div[data-testid="stExpander"] div[data-testid="column"]:last-child button:hover {
    background-color: #c82333 !important;
    color: white !important;
}

/* Chat message bubbles */
div[data-testid="stChatMessage"] {
    background: transparent !important;
    padding: 4px 0 !important;
}
div[data-testid="stChatMessageContent"] {
    background: white;
    border-radius: 12px;
    padding: 10px 14px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}
div[data-testid="stChatMessageContent"] * { color: #1a1f29 !important; }

/* IMPORTANT: Exclude buttons from the global color rule */
div.st-key-maya_chat *:not(button):not([data-testid="stButton"] *) { color: #1a1f29; }

div.st-key-maya_chat .chat-header-wrapper,
div.st-key-maya_chat .chat-header-wrapper * { color: white !important; }
div[data-testid="stChatMessageAvatarUser"], div[data-testid="stChatMessageAvatarAssistant"] {
    background: #444 !important;
}

/* Chat input container - FIXED TO BOTTOM */
div[data-testid="stChatInput"] {
    background: white !important;
    border-top: 1px solid #d0d5db;
    border-radius: 0 !important;
    position: sticky !important;
    bottom: 0 !important;
    z-index: 10 !important;
    flex-shrink: 0 !important;
    margin-top: auto !important;
}
div[data-testid="stChatInput"] textarea,
div[data-testid="stChatInput"] textarea::placeholder {
    color: #1a1f29 !important;
    background: white !important;
}

/* "Options" expander (⚙️ Options button) */
div.st-key-maya_chat div[data-testid="stExpander"] {
    background: #eef1f5 !important;
    border: 1px solid #b7c0cc !important;
    border-radius: 10px !important;
    margin-bottom: 8px !important;
    overflow: hidden;
    flex-shrink: 0 !important;
}
div.st-key-maya_chat div[data-testid="stExpander"] summary,
div.st-key-maya_chat div[data-testid="stExpander"] details summary {
    background: #eef1f5 !important;
    color: #0b2f5e !important;
}
div.st-key-maya_chat div[data-testid="stExpander"] summary p,
div.st-key-maya_chat div[data-testid="stExpander"] summary span {
    color: #0b2f5e !important;
    font-weight: 600 !important;
}
div.st-key-maya_chat div[data-testid="stExpander"] summary svg {
    fill: #0b2f5e !important;
}

/* The actual chat messages container - scrollable area */
.chat-messages-container {
    flex: 1;
    overflow-y: auto;
    padding: 8px 12px;
    background: #d9dde2;
}

/* Reopen bubble button when chat is closed - also anchored via a
   stable container key rather than an internal data-testid chain. */
div.st-key-reopen_bubble div[data-testid="stButton"] button,
div[data-testid="stVerticalBlock"]:has(div.reopen-anchor) div[data-testid="stButton"] button {
    position: fixed !important;
    bottom: 32px !important; right: 32px !important;
    left: auto !important; top: auto !important;
    width: 80px !important; height: 80px !important;
    border-radius: 50% !important;
    background: #0b2f5e url("__BOT_AVATAR_URL__") center center / cover no-repeat !important;
    color: transparent !important;
    font-size: 0 !important;
    line-height: 1 !important;
    box-shadow: 0 6px 20px rgba(0,0,0,0.3);
    overflow: hidden;
    z-index: 9999;
}
</style>
"""
st.markdown(_CHAT_CSS.replace("__BOT_AVATAR_URL__", BOT_AVATAR_URL), unsafe_allow_html=True)

# ---------------- Portal header ----------------
st.markdown(f"""
<div class="page-wrap">
<div class="portal-header">
    <div>
        <h1>{UNIVERSITY_NAME}</h1>
        <p>{STUDENT_NAME}</p>
    </div>
    <div class="portal-logo"><img class="portal-logo-img" src="https://auth.unitar.my/img/login-with-name.png" alt="UNITAR" /></div>
</div>
<div class="nav-row">
    {''.join(f'<div class="nav-pill" style="background:{color}">{label}</div>' for label, color in NAV_ITEMS)}
</div>
<div class="hero-wrap">
    <div class="hero" style="background-image: {(
        f"url({hero_image_data_uri})"
        if hero_image_data_uri
        else "linear-gradient(135deg, rgba(11,47,94,0.55), rgba(11,47,94,0.75)), repeating-linear-gradient(45deg, #c7ccd4 0 60px, #b9bfc9 60px 120px)"
    )};"></div>
</div>
<div class="portal-footer">{COPYRIGHT_TEXT}</div>
</div>
""", unsafe_allow_html=True)

# ---------------- Floating MAYA chat widget ----------------
if st.session_state.chat_open:
    with st.container(border=True, key="maya_chat"):
        st.markdown('<div class="chat-anchor"></div>', unsafe_allow_html=True)
        
        # Header with title
        st.markdown(f'''
        <div class="chat-header-wrapper">
            <span class="chat-header-title">{BOT_NAME}</span>
        </div>
        ''', unsafe_allow_html=True)
        
        # Chat messages area with fixed height
        with st.container(height=630):
            with st.expander("⚙️ Options", expanded=False):
                # Create a row with two buttons side by side
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Clear Conversation", key="clear_conversation", help="Clear all chat messages"):
                        st.session_state.messages = [
                            {"role": "assistant", "content": "👋 Hi there!\n\nMay I know your name?"}
                        ]
                        st.rerun()
                with col2:
                    if st.button("✕ Close Chat", key="close_chat_options", help="Close the chat window"):
                        st.session_state.chat_open = False
                        st.rerun()

            # Display messages
            for msg in st.session_state.messages:
                avatar = BOT_AVATAR_URL if msg["role"] == "assistant" else "🧑"
                with st.chat_message(msg["role"], avatar=avatar):
                    st.markdown(msg["content"])

            # Chat input - this will naturally appear at the bottom of the container
            user_input = st.chat_input("Type your question here...")

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        result = bot.get_response(user_input)
        st.session_state.messages.append({
            "role": "assistant",
            "content": result["response"],
            "debug": {"intent": result["intent"], "confidence": result["confidence"]},
        })
        st.rerun()
else:
    with st.container(key="reopen_bubble"):
        st.markdown('<div class="reopen-anchor"></div>', unsafe_allow_html=True)
        if st.button("💬", key="reopen_chat", help="Open MAYA"):
            st.session_state.chat_open = True
            st.rerun()
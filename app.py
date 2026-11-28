import sqlite3
import sys
import base64
import streamlit.components.v1 as components
from pathlib import Path
from streamlit_webrtc import webrtc_streamer, WebRtcMode
from services.camera_service import LatestFrameStore

import pandas as pd
import streamlit as st
import auth
import base64
import streamlit.components.v1 as components

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from services.ai_engine import BankingAIEngine
from services.banking_service import initialize_customer_banking
from services.transaction_service import get_transactions
from services.translation_service import (
    LANGUAGES,
    translate_text,
    translate_to_english as translate_to_english_service
)
from services.voice_service import transcribe_audio
from services.speech_service import generate_speech
# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="SWYNEX | Smart Banking",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_PATH = Path(getattr(auth, "DB_PATH", BASE_DIR / "swynex_users.db"))




# =====================================================
# LANGUAGE PREFERENCE STORAGE
# =====================================================

def initialize_preferences():
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS user_preferences (
                user_id INTEGER PRIMARY KEY,
                preferred_language TEXT NOT NULL DEFAULT 'English'
            )
        """)
        connection.commit()


def load_language(user_id):
    initialize_preferences()
    with sqlite3.connect(DB_PATH) as connection:
        row = connection.execute(
            "SELECT preferred_language FROM user_preferences WHERE user_id = ?",
            (user_id,)
        ).fetchone()
    return row[0] if row and row[0] in LANGUAGES else "English"


def save_language(user_id, language):
    if language not in LANGUAGES:
        return
    initialize_preferences()
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            INSERT INTO user_preferences (user_id, preferred_language)
            VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                preferred_language = excluded.preferred_language
        """, (user_id, language))
        connection.commit()



# =====================================================
# OFFLINE TRANSLATION ENGINE
# =====================================================

def tr(text):
    """Translate English interface text into selected language."""

    if text is None:
        return ""

    language = st.session_state.get(
        "preferred_language", "English"
    )

    if language == "English":
        return str(text)

    try:
        result = translate_text(str(text), language)
        st.session_state.pop("translation_error", None)
        return result or str(text)

    except Exception as error:
        st.session_state["translation_error"] = (
            f"{type(error).__name__}: {error}"
        )
        return str(text)


def translate_question_to_english(text):
    """Translate a user's question into English for Millie's FAQ engine."""

    language = st.session_state.get(
        "preferred_language", "English"
    )

    if language == "English":
        return text

    try:
        return translate_to_english_service(
            text,
            source_language=language
        )

    except Exception as error:
        st.session_state["translation_error"] = (
            f"{type(error).__name__}: {error}"
        )
        return text


# =====================================================
# AI ENGINE
# =====================================================

@st.cache_resource
def load_ai_engine():
    return BankingAIEngine()


try:
    ai_engine = load_ai_engine()
    ai_engine_error = None
except Exception as error:
    ai_engine = None
    ai_engine_error = str(error)


# =====================================================
# PROFESSIONAL LIGHT FINTECH DESIGN
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: #F3F7FD; color: #172554; }
[data-testid="stHeader"] { background: rgba(243,247,253,0.95); }
[data-testid="stSidebar"] { background: #FFFFFF; border-right: 1px solid #E6ECF5; }
[data-testid="stSidebar"] * { color: #263B62; }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1450px; }
h1, h2, h3, p, label { color: #172554; }
h1 { font-weight: 800; }
div[data-testid="stMetric"] {
    background: white; padding: 20px; border-radius: 16px;
    border: 1px solid #E6ECF5; box-shadow: 0 5px 18px rgba(30,64,175,0.05);
}
div[data-testid="stMetricLabel"] { color: #64748B !important; }
div[data-testid="stMetricValue"] { color: #172554 !important; font-weight: 750; }
.stButton > button {
    background: linear-gradient(100deg,#2563EB,#06B6D4);
    color: white !important; border: none; border-radius: 10px;
    font-weight: 600; min-height: 42px; transition: 0.2s ease;
}
.stButton > button:hover {
    background: linear-gradient(100deg,#1D4ED8,#0891B2);
    transform: translateY(-2px);
}
.hero {
    background: linear-gradient(115deg,#142B65,#2563EB,#16B9D1);
    padding: 35px 38px; border-radius: 22px; margin-bottom: 25px;
}
.hero h1, .hero p { color: white !important; }
.hero-tag {
    display: inline-block; padding: 7px 13px;
    background: rgba(255,255,255,0.16); border-radius: 20px;
    font-size: 12px; color: white; margin-bottom: 12px;
}
.section-heading {
    font-size: 21px; font-weight: 750; color: #172554;
    margin-top: 20px; margin-bottom: 13px;
}
.info-card {
    background: white; border: 1px solid #E6ECF5;
    border-radius: 16px; padding: 19px; min-height: 125px;
}
.assistant-banner {
    background: linear-gradient(110deg,#E9F2FF,#E9FCFA);
    border: 1px solid #D7E8F7; border-radius: 20px;
    padding: 25px; margin-top: 12px;
}
.assistant-banner h2 { color: #17336D; }
.chat-header {
    background: linear-gradient(110deg,#142B65,#2563EB,#16B9D1);
    padding: 22px; border-radius: 17px; margin-bottom: 20px;
}
.chat-header h2, .chat-header p { color: white !important; }
.chat-info {
    background: #EFF6FF; border: 1px solid #DBEAFE;
    border-radius: 12px; padding: 12px; color: #1E40AF; font-size: 12px;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# SESSION STATE
# =====================================================
if "millie_messages" not in st.session_state:
    st.session_state.millie_messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! I'm Millie, your SWYNEX banking assistant. "
                "How can I help you today?"
            )
        }
    ]

defaults = {
    "logged_in": False,
    "current_user": None,
    "banking_data": None,
    "page_navigation": "Dashboard",
    "preferred_language": "English",
    "millie_messages": [],
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def navigate_to(page_name):
    st.session_state.page_navigation = page_name


def change_language():
    selected = st.session_state.get("global_language_picker", "English")
    st.session_state.preferred_language = selected

    user = st.session_state.get("current_user")
    if user:
        save_language(user["id"], selected)


# =====================================================
# LOGIN AND REGISTRATION
# =====================================================

if not st.session_state.logged_in:

    st.markdown("""
    <div style="background:linear-gradient(115deg,#142B65,#2563EB,#16B9D1);
        padding:35px;border-radius:20px;color:white;margin-bottom:25px;text-align:center;">
        <h1 style="color:white;">🏦 SWYNEX</h1>
        <h2 style="color:white;">Banking made smarter.</h2>
        <p style="color:#E5F1FF;">Meet Millie, your intelligent multilingual banking assistant.</p>
        <p style="color:white;">🔒 Secure Banking · Smart Assistance · Simple Experience</p>
    </div>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 1.5, 1])

    with center:
        st.markdown("## Welcome to SWYNEX")
        st.caption("Sign in or create your account to continue.")
        login_tab, register_tab = st.tabs(["🔐 Login", "✨ Create Account"])

        with login_tab:
            st.markdown("### Welcome back!")
            with st.form("login_form"):
                identifier = st.text_input("Email Address or User ID",
                                           placeholder="Enter your email or User ID")
                password = st.text_input("Password", type="password",
                                         placeholder="Enter your password")
                login_button = st.form_submit_button("Sign In →", use_container_width=True)

                if login_button:
                    user = auth.authenticate_user(identifier, password)
                    if user:
                        try:
                            banking_data = initialize_customer_banking(user)
                            st.session_state.logged_in = True
                            st.session_state.current_user = user
                            st.session_state.banking_data = banking_data
                            st.session_state.preferred_language = load_language(user["id"])
                            st.session_state.global_language_picker = st.session_state.preferred_language
                            st.session_state.page_navigation = "Dashboard"
                            st.session_state.millie_messages = [{
                                "role": "assistant",
                                "content": tr("Hello! I'm Millie, your SWYNEX banking assistant. How can I help you today?")
                            }]
                            st.success("Login successful!")
                            st.rerun()
                        except Exception as error:
                            st.error("Unable to initialize demo banking services.")
                            st.exception(error)
                    else:
                        st.error("Invalid email/User ID or password.")

            st.caption("Forgot password? Secure email recovery will be added in a later development stage.")

        with register_tab:
            st.markdown("### Create your SWYNEX account")
            with st.form("register_form"):
                full_name = st.text_input("Full Name")
                email = st.text_input("Email Address")
                phone = st.text_input("Phone Number")
                user_id = st.text_input("Create User ID")
                new_password = st.text_input("Create Password", type="password")
                confirm_password = st.text_input("Confirm Password", type="password")
                agree = st.checkbox("I agree to the SWYNEX demo application's terms.")
                register_button = st.form_submit_button("Create Account →", use_container_width=True)

                if register_button:
                    if new_password != confirm_password:
                        st.error("Passwords do not match.")
                    elif not agree:
                        st.error("Please accept the terms.")
                    else:
                        success, message = auth.register_user(
                            full_name, email, phone, user_id, new_password
                        )
                        if success:
                            st.success(message)
                            st.info("Please sign in using your new credentials.")
                        else:
                            st.error(message)

    st.stop()


# =====================================================
# SIDEBAR - GLOBAL LANGUAGE SELECTOR AND NAVIGATION
# =====================================================


# =====================================================
# SIDEBAR - GLOBAL LANGUAGE SELECTOR AND NAVIGATION
# =====================================================

with st.sidebar:

    st.markdown("""
    <div style="padding:10px 5px 15px 5px;">
        <div style="font-size:29px;font-weight:800;color:#1D4ED8;">🏦 SWYNEX</div>
        <div style="font-size:10px;letter-spacing:2px;color:#8292AC;">SMART BANKING EXPERIENCE</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown(f"**{tr('APPLICATION LANGUAGE')}**")

    if "global_language_picker" not in st.session_state:
        st.session_state.global_language_picker = st.session_state.preferred_language

    st.selectbox(
        "Choose language",
        list(LANGUAGES.keys()),
        key="global_language_picker",
        on_change=change_language,
        label_visibility="collapsed"
    )

    st.caption(tr("The selected language applies across the dashboard."))
    if st.session_state.get("translation_error"):
       st.warning(
        "Offline translation issue: "
        + st.session_state.translation_error
    )
    st.divider()
    st.markdown(f"**{tr('MAIN MENU')}**")

    page_options = [
        "Dashboard",
        "Activity & Analytics",
        "Text Chat",
        "Voice Assistant",
        "Language Settings"
    ]

    if st.session_state.page_navigation not in page_options:
        st.session_state.page_navigation = "Dashboard"

    page = st.radio(
        tr("Navigation"),
        page_options,
        format_func=tr,
        key="page_navigation",
        label_visibility="collapsed"
    )


    st.divider()
    st.markdown(f"**{tr('BANKING SERVICES')}**")

    service_options = [
        "Accounts & Loans", "Card Services", "Security Centre",
        "Customer Support", "Support Tickets", "Chat History"
    ]

    service_labels = [tr(item) for item in service_options]
    service_label_to_value = dict(zip(service_labels, service_options))

    selected_service_label = st.radio(
        tr("Services"),
        service_labels,
        index=None,
        key="translated_service_navigation"
    )

    service = service_label_to_value.get(selected_service_label)

    st.divider()
    st.markdown(f"**{tr('ACCOUNT')}**")
    st.caption(f"👤 {st.session_state.current_user['full_name']}")

    if st.button(f"🚪 {tr('Logout')}", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.current_user = None
        st.session_state.banking_data = None
        st.session_state.millie_messages = []
        st.session_state.page_navigation = "Dashboard"
        st.session_state.pop("global_language_picker", None)
        st.rerun()

    st.markdown(f"""
    <div style="background:#EFF6FF;padding:13px;border-radius:12px;margin-top:25px;">
        <div style="font-weight:700;color:#1D4ED8;">✦ {tr('Millie is online')}</div>
        <div style="font-size:11px;color:#64748B;">{tr('Your AI banking assistant')}</div>
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# HEADER
# =====================================================

col_title, col_search = st.columns([3, 1])
with col_title:
    st.markdown(f"### SWYNEX | {tr(page)}")
with col_search:
    st.text_input(" ", placeholder=f"🔍 {tr('Search banking services...')}",
                  label_visibility="collapsed")


# =====================================================
# DASHBOARD
# =====================================================

if page == "Dashboard":
    st.markdown(f"""
    <div class="hero">
        <div class="hero-tag">✦ {tr('YOUR SMART BANKING SPACE')}</div>
        <h1>{tr('Welcome back!')} 👋</h1>
        <p>{tr('Manage your financial activity, explore banking services and get instant assistance from Millie.')}</p>
        <p><b>{tr('Secure banking. Smarter assistance. Simpler experience.')}</b></p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f'<div class="section-heading">{tr("Your Financial Overview")}</div>',
                unsafe_allow_html=True)
    st.caption(tr("Sample demonstration information — not real bank data."))

    c1, c2, c3, c4 = st.columns(4)
    account_balance = st.session_state.banking_data["account"]["balance"]
    c1.metric(tr("💳 Total Balance"), f"₹{account_balance:,.2f}", tr("Demo Account"))
    c2.metric(tr("📉 Monthly Spending"), "₹18,450", "-2.4%")
    c3.metric(tr("💰 Monthly Savings"), "₹12,500", "+8.1%")
    c4.metric(tr("📊 Transactions"), "32", "+4")

    st.markdown(f'<div class="section-heading">{tr("Financial Analytics")}</div>',
                unsafe_allow_html=True)
    left, right = st.columns([1.8, 1])

    with left:
        with st.container(border=True):
            st.markdown(f"#### {tr('Spending & Income Trends')}")
            st.caption(tr("Illustrative monthly financial activity"))
            chart_data = pd.DataFrame({
                tr("Income"): [25000, 28000, 26000, 32000, 35000, 38000],
                tr("Expenses"): [12000, 15000, 11000, 18000, 14000, 16000]
            }, index=[tr(x) for x in ["Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]])
            st.line_chart(chart_data, height=280)

    with right:
        with st.container(border=True):
            st.markdown(f"#### {tr('Savings Goals')}")
            st.markdown("<h2 style='color:#2563EB;font-size:30px;'>₹50,000</h2>",
                        unsafe_allow_html=True)
            st.caption(tr("Target savings amount"))
            st.progress(0.65)
            st.markdown(f"**65% {tr('completed')}**")
            st.divider()
            st.markdown(f"#### {tr('Financial Health')}")
            st.success(tr("Your sample financial activity is on track."))

    st.markdown(f'<div class="section-heading">{tr("Quick Banking Services")}</div>',
                unsafe_allow_html=True)
    quick_actions = [
        ("💳", "Card Services", "Manage card-related queries"),
        ("🔒", "Security Centre", "Banking safety information"),
        ("🏦", "Accounts & Loans", "Account and loan assistance"),
        ("🎫", "Customer Support", "Get help and support")
    ]
    columns = st.columns(4)
    for col, item in zip(columns, quick_actions):
        with col:
            st.markdown(f"""
            <div class="info-card">
                <div style="font-size:24px;margin-bottom:9px;">{item[0]}</div>
                <div style="font-size:14px;font-weight:700;color:#172554;">{tr(item[1])}</div>
                <div style="font-size:12px;color:#718096;margin-top:6px;">{tr(item[2])}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown(f'<div class="section-heading">{tr("Recent Transactions")}</div>',
                unsafe_allow_html=True)
    records = get_transactions(st.session_state.current_user["id"])
    rows = []
    for item in records[:5]:
        amount = float(item["amount"])
        formatted = f"-₹{amount:,.2f}" if item["transaction_type"] == "Debit" else f"+₹{amount:,.2f}"
        rows.append({
            tr("Date"): pd.to_datetime(item["transaction_date"]).strftime("%d %b %Y"),
            tr("Description"): tr(item["description"]),
            tr("Type"): tr(item["transaction_type"]),
            tr("Amount"): formatted,
            tr("Status"): tr(item["status"])
        })
    if rows:
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    else:
        st.info(tr("No transactions available yet."))

    st.markdown(f"""
    <div class="assistant-banner">
        <div style="font-size:12px;color:#0D9488;font-weight:700;">{tr('YOUR AI BANKING COMPANION')}</div>
        <h2>{tr('Meet Millie')} ✦</h2>
        <p style="color:#526783;">{tr('Your multilingual banking assistant is ready to help. Choose how you would like to communicate.')}</p>
    </div>
    """, unsafe_allow_html=True)
    # ==========================================
    # MILLIE - TEXT AND VOICE ASSISTANTS
    # ==========================================

    avatar_path = BASE_DIR / "assets" / "millie_avatar.png"

    m1, m2 = st.columns(2, gap="large")

    with m1:

        st.markdown(f"### 💬 {tr('Text Chat')}")

        if avatar_path.exists():
            st.image(str(avatar_path), width=110)

        st.caption(
            tr("Chat with Millie and receive written banking answers.")
        )

        st.button(
            tr("Start Text Chat"),
            use_container_width=True,
            on_click=navigate_to,
            args=("Text Chat",),
            key="dashboard_text_chat"
        )

        with m2:
            st.markdown(f"### 🎙️ {tr('Voice Assistant')}")

        if avatar_path.exists():
            st.image(str(avatar_path), width=110)

        st.caption(
            tr("Speak to Millie and listen to her banking answers.")
        )

        st.button(
            tr("Start Voice Chat"),
            use_container_width=True,
            on_click=navigate_to,
            args=("Voice Assistant",),
            key="dashboard_voice_chat"
        )
# =====================================================
# MILLIE TEXT CHAT
# =====================================================

elif page == "Text Chat":
    st.title(f"💬 {tr('Chat with Millie')}")
    st.caption(tr("SWYNEX Intelligent Banking FAQ Assistant"))
    st.markdown(f"""
    <div class="chat-header">
        <h2>✦ Millie</h2>
        <p>{tr('Your intelligent banking assistance companion')}</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(f"""
    <div class="chat-info">
        🔒 {tr('Never enter your real OTP, PIN, password, CVV or confidential banking details.')}
    </div>
    """, unsafe_allow_html=True)

    if ai_engine_error:
        st.error(tr("The AI engine could not be loaded."))
        st.code(ai_engine_error)
    else:
        st.markdown(f"#### {tr('Suggested questions')}")
        suggestions = [
            "My UPI money got deducted but payment failed",
            "I lost my ATM card",
            "How do I calculate my loan EMI?",
            "Someone is asking for my OTP"
        ]
        suggestion_columns = st.columns(2)
        for index, suggestion in enumerate(suggestions):
            with suggestion_columns[index % 2]:
                st.button(
                    tr(suggestion),
                    key=f"suggestion_{index}",
                    use_container_width=True,
                    on_click=lambda question=suggestion: st.session_state.update(
                        {"pending_question": question}
                    )
                )

        st.divider()
        for message in st.session_state.millie_messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                if message.get("metadata"):
                    metadata = message["metadata"]
                    st.caption(
                        f"{tr('Category')}: {tr(metadata['category'])} | "
                        f"{tr('Similarity score')}: {metadata['confidence']:.3f}"
                    )

        pending = st.session_state.pop("pending_question", None)
        typed_question = st.chat_input(tr("Ask Millie a banking question..."))
        question = pending or typed_question

        if question:
            st.session_state.millie_messages.append({
                "role": "user",
                "content": tr(question)
            })
            try:
                english_question = translate_question_to_english(question)
                result = ai_engine.get_response(english_question)
                answer = tr(result["answer"])
                st.session_state.millie_messages.append({
                    "role": "assistant",
                    "content": answer,
                    "metadata": {
                        "category": result["category"],
                        "confidence": result["confidence"]
                    }
                })
            except Exception as error:
                st.session_state.millie_messages.append({
                    "role": "assistant",
                    "content": tr("Sorry, I could not process that question. Please try again.")
                })
            st.rerun()

        if st.button(f"🗑️ {tr('Clear Conversation')}"):
            st.session_state.millie_messages = [{
                "role": "assistant",
                "content": tr("Hello! I'm Millie, your SWYNEX banking assistant. How can I help you today?")
            }]
            st.rerun()








# =====================================================
# MILLIE VOICE ASSISTANT
# =====================================================

elif page == "Voice Assistant":

    st.title("🎙️ Voice Assistant")
    st.caption("Speak with Millie and receive spoken banking assistance.")

    avatar_path = BASE_DIR / "assets" / "millie_avatar.png"

    left, right = st.columns([1, 2], gap="large")

    with left:
        if avatar_path.exists():
            st.image(str(avatar_path), width=220)
        else:
            st.warning("Millie avatar image not found.")

        st.markdown("### ✦ Millie")
        st.caption("Your SWYNEX AI Banking Assistant")

    with right:

        st.subheader("Talk to Millie")

        selected_language = st.session_state.get(
            "preferred_language", "English"
        )

        st.info(f"Current language: {selected_language}")

        st.markdown("#### 🎤 Speak your question")

        audio_recording = st.audio_input(
            "Record your question",
            sample_rate=16000,
            key="millie_voice_recording"
        )

        voice_clicked = st.button(
            "🎙️ Send voice question",
            use_container_width=True,
            disabled=audio_recording is None,
            key="millie_voice_send"
        )

        st.divider()

        st.markdown("#### ⌨️ Or type your question")

        typed_question = st.text_input(
            "Your banking question",
            placeholder="Example: What is my account balance?",
            key="millie_voice_typed_question"
        )

        text_clicked = st.button(
            "Send text question",
            use_container_width=True,
            disabled=not typed_question.strip(),
            key="millie_voice_text_send"
        )

        question = None

        # Process recorded voice
        if voice_clicked and audio_recording is not None:
            try:
                with st.spinner("Millie is listening..."):
                    question = transcribe_audio(
                        audio_recording,
                        language=selected_language
                    )

                if question:
                    st.success("Millie understood your voice.")
                    st.write("You said:", question)
                else:
                    st.warning("Could not understand the recording. Try again.")

            except Exception as error:
                st.error(f"Voice recognition error: {error}")

        # Process typed question
        elif text_clicked:
            question = typed_question.strip()

        # Generate Millie's answer
        if question:

            if ai_engine is None:
                st.error("Millie's AI engine is unavailable.")
                st.code(ai_engine_error or "Unknown AI engine error.")

            else:
                try:
                    with st.spinner("Millie is preparing your answer..."):

                        english_question = translate_question_to_english(
                            question
                        )

                        result = ai_engine.get_response(english_question)

                        answer = (
                            result.get("answer", "I could not find an answer.")
                            if isinstance(result, dict)
                            else str(result)
                        )

                        localized_answer = tr(answer)

                    st.divider()
                    st.markdown("### 💬 Millie's Answer")
                    st.success(localized_answer)

                    st.markdown("### 🔊 Listen to Millie")

                    try:
                        with st.spinner("Millie is speaking..."):
                            speech_audio = generate_speech(
                                localized_answer,
                                language=selected_language
                            )

                        if speech_audio:
                            st.audio(
                                speech_audio,
                                format="audio/mpeg"
                            )

                    except Exception as speech_error:
                        st.warning(
                            f"Speech output unavailable: {speech_error}"
                        )

                except Exception as error:
                    st.error(f"Millie encountered an error: {error}")


# =====================================================
# LANGUAGE SETTINGS
# =====================================================

elif page == "Language Settings":
    st.title(f"🌍 {tr('Language Settings')}")
    st.write(
        tr("Choose the language you prefer when using the entire SWYNEX application.")
    )
    st.info(
        tr("Use the language selector in the sidebar. Your choice is saved to your account and applies across all pages.")
    )
    st.markdown(
        f"**{tr('Current application language')}: "
        f"{tr(st.session_state.preferred_language)}**"
    )
    st.caption(
        tr("Your language preference applies across the application.")
    )


# =====================================================
# BANKING SERVICES
# =====================================================

if service is not None:
    st.divider()
    st.title(tr(service))

    if service == "Accounts & Loans":
        st.write(tr("Explore account and loan assistance."))
        account = st.session_state.banking_data.get("account", {})
        st.metric(tr("Demo account balance"), f"₹{account.get('balance', 0):,.2f}")
        st.info(tr("Ask Millie about your demo account and loan information."))
    elif service == "Card Services":
        st.write(tr("Get help with debit and credit cards."))
        st.info(tr("Ask Millie about lost cards, blocked cards and card FAQs."))
    elif service == "Security Centre":
        st.warning(tr("Never share your PIN, OTP, CVV or banking password."))
        st.write(tr("Security awareness and safe banking information."))
    elif service == "Customer Support":
        st.write(tr("Welcome to the SWYNEX customer support centre."))
        st.info(tr("Self-service assistance and help resources."))
    elif service == "Support Tickets":
        st.write(tr("Your support ticket centre."))
        st.info(tr("Ticket creation and tracking will be implemented later."))
    elif service == "Chat History":
        st.write(tr("Your current conversation with Millie."))
        for message in st.session_state.millie_messages:
            with st.chat_message(message["role"]):
                st.write(message["content"])


# =====================================================
# FOOTER
# =====================================================

st.divider()
st.markdown(f"""
<div style="text-align:center;padding:10px;color:#8190A8;font-size:12px;">
    <b>SWYNEX</b> · {tr('Powered by intelligent banking assistance')}
    <br>
    {tr('Demo application · No real banking transactions are performed')}
</div>
""", unsafe_allow_html=True)

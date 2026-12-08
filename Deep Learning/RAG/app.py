import os
import time
import html

import streamlit as st
import chromadb
import google.generativeai as genai
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

from read_files import read_file
from chunk_text import chunking_text
from embed_and_store import embed_and_store
from ask_query import ask

load_dotenv()

st.set_page_config(
    page_title="ASU Compass",
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="expanded",
)

USER_AVATAR = "🧑‍🎓"
BOT_AVATAR = "🎓"

SUGGESTIONS = [
    "What are the requirements for graduation?",
    "How is the cumulative GPA calculated?",
    "What happens if I exceed the absence limit?",
    "How many credit hours can I register per semester?",
]

# --------------------------------------------------------------------------- #
# Styling
# ink #0A0E1A | panel #111729 | raised #172036 | line #253049
# text #E8ECF5 | muted #8A96B0 | brass #E3B15C | sky #6C9BFF
# --------------------------------------------------------------------------- #
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..800&family=Instrument+Sans:wght@400;500;600&display=swap');

:root{
  --ink:#0A0E1A; --panel:#111729; --raised:#172036; --line:#253049;
  --text:#E8ECF5; --muted:#8A96B0; --brass:#E3B15C; --sky:#6C9BFF;
}
html, body, .stApp, [class*="st-"], button, input, textarea{
  font-family:'Instrument Sans', system-ui, sans-serif;
}
h1, h2, h3{ font-family:'Bricolage Grotesque','Instrument Sans',sans-serif; letter-spacing:-0.02em; }

.stApp{
  background:
    radial-gradient(820px 420px at 50% -8%, rgba(227,177,92,.13), transparent 62%),
    radial-gradient(600px 400px at 100% 30%, rgba(108,155,255,.07), transparent 60%),
    var(--ink);
  color:var(--text);
}
header[data-testid="stHeader"]{ background:transparent; }
[data-testid="stToolbar"], #MainMenu, footer{ display:none !important; }
.block-container{ max-width:820px; padding-top:2.2rem; padding-bottom:8rem; }

/* hero: settles in once on load */
.hero{ padding:3rem 0 1.4rem; animation:settle .9s cubic-bezier(.2,.7,.2,1) both; }
.hero h1{ font-size:clamp(2.2rem, 6.4vw, 3.9rem); line-height:1.02; font-weight:700; margin:1rem 0; color:var(--text); }
.hero p{ color:var(--muted); font-size:1.08rem; max-width:34rem; line-height:1.55; margin:0; }
@keyframes settle{ from{opacity:0; transform:translateY(14px); filter:blur(6px);} to{opacity:1; transform:none; filter:none;} }

.pill{
  display:inline-flex; align-items:center; gap:.55rem; padding:.32rem .8rem;
  border:1px solid var(--line); border-radius:999px; background:rgba(17,23,41,.7);
  color:var(--muted); font-size:.84rem;
}
.dot{ width:8px; height:8px; border-radius:50%; background:var(--brass); animation:pulse 2.2s infinite; }
@keyframes pulse{ 0%{ box-shadow:0 0 0 0 rgba(227,177,92,.6);} 70%{ box-shadow:0 0 0 9px rgba(227,177,92,0);} 100%{ box-shadow:0 0 0 0 rgba(227,177,92,0);} }

.topbar{ display:flex; align-items:center; justify-content:space-between; padding:.2rem 0 1.2rem; border-bottom:1px solid var(--line); margin-bottom:1.2rem; }
.wordmark{ font-family:'Bricolage Grotesque',sans-serif; font-weight:700; font-size:1.35rem; color:var(--text); }
.wordmark small{ color:var(--muted); font-family:'Instrument Sans',sans-serif; font-weight:400; font-size:.85rem; margin-left:.6rem; }

/* chat */
[data-testid="stChatMessage"]{
  background:var(--panel); border:1px solid var(--line); border-radius:18px;
  padding:1rem 1.15rem; margin-bottom:.9rem;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]){
  background:linear-gradient(180deg, rgba(108,155,255,.10), rgba(108,155,255,.04));
  border-color:rgba(108,155,255,.28);
}
[data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li{
  color:var(--text); line-height:1.65; unicode-bidi:plaintext; text-align:start; /* Arabic flows right-to-left */
}

/* buttons */
.stButton > button{
  width:100%; justify-content:flex-start; text-align:left; height:auto; white-space:normal;
  padding:.95rem 1.05rem; background:var(--panel); color:var(--text);
  border:1px solid var(--line); border-radius:14px; transition:border-color .15s, background .15s;
}
.stButton > button:hover{ border-color:var(--brass); background:var(--raised); color:var(--text); }
.stButton > button:focus-visible{ outline:2px solid var(--brass); outline-offset:2px; }

/* input */
[data-testid="stBottom"] > div{ background:transparent; }
[data-testid="stChatInput"]{ background:var(--panel); border:1px solid var(--line); border-radius:16px; }
[data-testid="stChatInput"]:focus-within{ border-color:var(--brass); box-shadow:0 0 0 3px rgba(227,177,92,.15); }
[data-testid="stChatInput"] textarea{
    color: #E3B15C !important;
    -webkit-text-fill-color: #E3B15C !important;
}
/* sidebar */
[data-testid="stSidebar"]{ background:var(--panel); border-right:1px solid var(--line); }
.side-title{ font-family:'Bricolage Grotesque',sans-serif; font-size:1.5rem; font-weight:700; margin:.2rem 0 .1rem; }
.side-sub{ color:var(--muted); font-size:.88rem; margin-bottom:1.2rem; }
.stat{ background:var(--raised); border:1px solid var(--line); border-radius:14px; padding:.8rem 1rem; margin:.4rem 0 1.1rem; }
.stat b{ font-family:'Bricolage Grotesque',sans-serif; font-size:1.7rem; color:var(--brass); display:block; line-height:1.1; }
.stat span{ color:var(--muted); font-size:.85rem; }

@media (prefers-reduced-motion: reduce){ .hero, .dot{ animation:none; } }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
PDF_PATH = os.getenv("PDF_PATH")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
CHROMA_PATH = os.getenv("CHROMA_PATH")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "asu-bylaw")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 500))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 80))
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", 0.3))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
LLM = os.getenv("LLM", "gemini-2.5-flash")

if not (PDF_PATH and GOOGLE_API_KEY and CHROMA_PATH):
    st.error("ASU Compass can't start yet. Add PDF_PATH, GOOGLE_API_KEY and CHROMA_PATH to your .env file, then reload.")
    st.stop()

if not os.path.isfile(PDF_PATH):
    st.error(f"The PDF wasn't found at {PDF_PATH}. Check PDF_PATH in your .env file.")
    st.stop()

os.makedirs(CHROMA_PATH, exist_ok=True)


# --------------------------------------------------------------------------- #
# Models
# --------------------------------------------------------------------------- #
@st.cache_resource(show_spinner=False)
def load_embedding_model():
    return SentenceTransformer(EMBEDDING_MODEL)


@st.cache_resource(show_spinner=False)
def load_llm(api_key, model_name):
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(model_name=model_name)


@st.cache_resource(show_spinner=False)
def load_collection(db_path, collection_name):
    client = chromadb.PersistentClient(path=db_path)
    return client.get_or_create_collection(name=collection_name)


embed_model = load_embedding_model()
llm = load_llm(GOOGLE_API_KEY, LLM)
collection = load_collection(CHROMA_PATH, COLLECTION_NAME)

# Process the PDF only if the collection is empty
if collection.count() == 0:
    with st.spinner("Preparing the ByLaw. The first run takes a minute while it is indexed."):
        text = read_file(PDF_PATH)
        if not text.strip():
            st.error("No text could be extracted from this PDF. If it is a scan, run OCR on it first.")
            st.stop()
        chunks = chunking_text(text, CHUNK_SIZE, CHUNK_OVERLAP)
        embed_and_store(chunks, embed_model, collection)

# --------------------------------------------------------------------------- #
# State and helpers
# --------------------------------------------------------------------------- #
if "messages" not in st.session_state:
    st.session_state.messages = []


def queue_question(q):
    st.session_state.pending = q


def typewriter(text, delay=0.012):
    """Reveal the finished answer word by word."""
    for word in text.split(" "):
        yield word + " "
        time.sleep(delay)


# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.markdown(
        '<div class="side-title">ASU Compass</div>'
        '<div class="side-sub">Faculty of Engineering, Ain Shams University</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="stat"><b>{collection.count():,}</b>'
        f'<span>passages indexed from {html.escape(os.path.basename(PDF_PATH))}</span></div>',
        unsafe_allow_html=True,
    )
    topk = st.slider("Passages to read", 1, 8, 3, help="More passages give broader context but can add noise.")
    temperature = st.slider("Creativity", 0.0, 1.0, float(LLM_TEMPERATURE), 0.05, help="Keep it low for exact bylaw answers.")
    st.write("")
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# --------------------------------------------------------------------------- #
# Header / empty state
# --------------------------------------------------------------------------- #
if not st.session_state.messages:
    st.markdown(
        '<div class="hero"><span class="pill"><span class="dot"></span>ByLaw knowledge base ready</span>'
        '<h1>Every rule in the bylaw, one question away.</h1>'
        '<p>Ask in English or Arabic. ASU Compass reads the Faculty of Engineering ByLaw and answers from it.</p></div>',
        unsafe_allow_html=True,
    )
    cols = st.columns(2)
    for i, q in enumerate(SUGGESTIONS):
        cols[i % 2].button(q, key=f"sugg{i}", on_click=queue_question, args=(q,))
else:
    st.markdown(
        '<div class="topbar"><div class="wordmark">ASU Compass<small>Engineering ByLaw</small></div>'
        '<span class="pill"><span class="dot"></span>Online</span></div>',
        unsafe_allow_html=True,
    )

# --------------------------------------------------------------------------- #
# Conversation
# --------------------------------------------------------------------------- #
for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar=USER_AVATAR if message["role"] == "user" else BOT_AVATAR):
        st.markdown(message["content"])

query = st.chat_input("Ask anything about the Engineering ByLaw...") or st.session_state.pop("pending", None)

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user", avatar=USER_AVATAR):
        st.markdown(query)

    with st.chat_message("assistant", avatar=BOT_AVATAR):
        try:
            with st.spinner("Searching the ByLaw..."):
                answer = ask(query, embed_model, collection, llm, topk, temperature)
            st.write_stream(typewriter(answer))
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except Exception as e:
            st.session_state.messages.pop()  # drop the unanswered question
            st.error(f"The answer couldn't be generated: {e}. Check your API key and connection, then ask again.")
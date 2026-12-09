import json
import os
import urllib.request

import streamlit as st
from dotenv import load_dotenv

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Gemma AI | LangChain Playground",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==========================================
# 2. ENVIRONMENT CONFIGURATION
# ==========================================
# Settings are read from (in order): real environment variables, the local
# .env file, then Streamlit secrets (used on Streamlit Community Cloud).

load_dotenv()


def get_setting(name, default=None):
    value = os.getenv(name)
    if value:
        return value
    try:
        value = st.secrets.get(name)  # raises if no secrets file exists
    except Exception:
        value = None
    return str(value) if value else default


OLLAMA_MODEL = get_setting("OLLAMA_MODEL", "gemma:2b")
OLLAMA_BASE_URL = get_setting("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")

GROQ_API_KEY = get_setting("GROQ_API_KEY")
GROQ_MODEL = get_setting("GROQ_MODEL", "llama-3.1-8b-instant")

LANGSMITH_API_KEY = get_setting("LANGSMITH_API_KEY")
LANGSMITH_PROJECT = get_setting("LANGSMITH_PROJECT", "LangChain-Gemma-Chatbot")

TRACING_ENABLED = (
    get_setting("LANGSMITH_TRACING", "false").lower() == "true"
    and bool(LANGSMITH_API_KEY)
)

# LangSmith reads its configuration from environment variables.
os.environ["LANGSMITH_TRACING"] = str(TRACING_ENABLED).lower()
if TRACING_ENABLED:
    os.environ["LANGSMITH_API_KEY"] = LANGSMITH_API_KEY
    os.environ["LANGSMITH_PROJECT"] = LANGSMITH_PROJECT


# ==========================================
# 3. BACKEND DETECTION (Ollama -> Groq fallback)
# ==========================================

@st.cache_data(ttl=10, show_spinner=False)
def check_ollama(base_url):
    """Return (reachable, installed_model_names, error_message)."""
    try:
        with urllib.request.urlopen(f"{base_url}/api/tags", timeout=3) as resp:
            data = json.load(resp)
        return True, [m["name"] for m in data.get("models", [])], ""
    except Exception as exc:
        return False, [], str(exc)


def model_installed(model, installed):
    # "gemma:2b" should also match "gemma:2b-instruct-q4_0" etc.
    return any(name == model or name.startswith(model) for name in installed)


def pick_backend():
    """Decide which LLM backend to use. Returns a dict describing it."""
    reachable, installed, error = check_ollama(OLLAMA_BASE_URL)

    if reachable and model_installed(OLLAMA_MODEL, installed):
        return {"provider": "Ollama", "model": OLLAMA_MODEL, "runtime": f"Local ({OLLAMA_BASE_URL})"}

    if GROQ_API_KEY:
        return {"provider": "Groq", "model": GROQ_MODEL, "runtime": "Cloud (fallback)"}

    if not reachable:
        problem = (
            f"Cannot reach Ollama at `{OLLAMA_BASE_URL}` ({error}). "
            "Ollama can't run on Streamlit Community Cloud, so this "
            "address only works when you run the app on the same PC as Ollama."
        )
    else:
        problem = (
            f"Ollama is running but the model `{OLLAMA_MODEL}` is not installed. "
            f"Run `ollama pull {OLLAMA_MODEL}`."
        )
    return {"provider": None, "model": None, "runtime": None, "problem": problem}


backend = pick_backend()


# ==========================================
# 4. INITIALIZE SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ==========================================
# 5. LOAD MODEL AND CHAIN
# ==========================================

@st.cache_resource
def create_chain(provider, model, base_url):
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a helpful AI assistant. "
                "Give clear, accurate and beginner-friendly answers.",
            ),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{question}"),
        ]
    )

    if provider == "Ollama":
        from langchain_ollama import ChatOllama

        llm = ChatOllama(model=model, base_url=base_url, temperature=0.7)
    else:
        from langchain_groq import ChatGroq

        llm = ChatGroq(model=model, api_key=GROQ_API_KEY, temperature=0.7)

    return prompt | llm | StrOutputParser()


# ==========================================
# 6. SIDEBAR
# ==========================================

with st.sidebar:
    st.title("🤖 Gemma AI")
    st.caption("LangChain + Ollama + LangSmith")

    st.divider()

    st.subheader("Model Information")

    if backend["provider"]:
        st.write(f"**Model:** {backend['model']}")
        st.write(f"**Provider:** {backend['provider']}")
        st.write(f"**Runtime:** {backend['runtime']}")
    else:
        st.error("No model backend available")

    st.divider()

    st.subheader("Monitoring")

    if TRACING_ENABLED:
        st.success("LangSmith Tracing Enabled")
        st.write(f"**Project:** {LANGSMITH_PROJECT}")
        st.link_button("Open LangSmith Dashboard", "https://smith.langchain.com/")
    else:
        st.warning("LangSmith Tracing Disabled")
        st.caption(
            "Set LANGSMITH_API_KEY and LANGSMITH_TRACING=true in your "
            ".env file (local) or Streamlit secrets (cloud)."
        )

    st.divider()

    st.subheader("Session Statistics")
    st.metric("Total Messages", len(st.session_state.messages))

    if st.button("Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("Built as a hands-on LangChain learning project.")


# ==========================================
# 7. MAIN CHAT INTERFACE
# ==========================================

st.title("Gemma AI Playground")
st.markdown("### Your personal AI assistant powered by LangChain and Ollama.")
st.caption(
    "Ask questions, explore AI concepts and monitor "
    "your application executions through LangSmith."
)
st.divider()

if not backend["provider"]:
    st.error(backend["problem"])
    st.info(
        "**Fix it one of these ways:**\n\n"
        "1. **Run locally:** install Ollama, run `ollama pull gemma:2b`, then "
        "`streamlit run app.py` on the same PC.\n"
        "2. **Deployed on Streamlit Cloud:** add a free `GROQ_API_KEY` to the app's "
        "*Settings → Secrets* and the app will use a hosted model instead.\n"
        "3. **Remote Ollama:** expose your Ollama server through a tunnel "
        "(e.g. `cloudflared`/`ngrok`) and set `OLLAMA_BASE_URL` in the secrets."
    )

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ==========================================
# 8. USER INPUT AND MODEL EXECUTION
# ==========================================

user_input = st.chat_input(
    "Ask Gemma anything...",
    disabled=not backend["provider"],
)

if user_input:
    # Build LangChain history from the messages *before* this question.
    chat_history = [
        HumanMessage(content=m["content"]) if m["role"] == "user"
        else AIMessage(content=m["content"])
        for m in st.session_state.messages
    ]

    with st.chat_message("user"):
        st.markdown(user_input)

    try:
        chain = create_chain(backend["provider"], backend["model"], OLLAMA_BASE_URL)

        with st.chat_message("assistant"):
            response = st.write_stream(
                chain.stream(
                    {"question": user_input, "chat_history": chat_history},
                    config={
                        "run_name": "Gemma-Chat-Execution",
                        "tags": ["streamlit", backend["provider"].lower(), "chatbot"],
                        "metadata": {
                            "model": backend["model"],
                            "application": "Gemma AI Playground",
                            "project": LANGSMITH_PROJECT,
                        },
                    },
                )
            )

        # Only save the exchange once it succeeded.
        st.session_state.messages.append({"role": "user", "content": user_input})
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()  # refresh the sidebar message counter

    except Exception as e:
        st.error(f"Something went wrong: {e}")
        check_ollama.clear()  # re-detect the backend on the next message


# ==========================================
# 9. FOOTER
# ==========================================

st.divider()
st.caption("Built with ❤️ using Streamlit, LangChain, Ollama and LangSmith.")

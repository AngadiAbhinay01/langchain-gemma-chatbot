# langchain-gemma-chatbot
Chatbot using LangChain, Ollama (Gemma 2B) and LangSmith monitoring, built with Streamlit.

## Run locally (uses Ollama)
```
ollama pull gemma:2b
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
Ollama cannot run on Streamlit Cloud. Add this under *Settings -> Secrets* so the app
falls back to a hosted model (free key from console.groq.com):
```
GROQ_API_KEY = "gsk_..."
# optional LangSmith tracing
LANGSMITH_API_KEY = "..."
LANGSMITH_TRACING = "true"
```
Or point `OLLAMA_BASE_URL` at an Ollama server you expose through a tunnel.

Copy `.env.example` to `.env` for local settings. Never commit `.env`.

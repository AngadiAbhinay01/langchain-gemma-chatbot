# 🤖 Gemma AI Playground
![Python](https://img.shields.io/badge/Python-3.10+-blue)
![LangChain](https://img.shields.io/badge/LangChain-LLM%20Framework-green)
![Ollama](https://img.shields.io/badge/Ollama-Gemma%202B-orange)
![LangSmith](https://img.shields.io/badge/LangSmith-Monitoring-red)
![Streamlit](https://img.shields.io/badge/Streamlit-Deployed-success)

An end-to-end **LLM Chatbot Project** that runs **Gemma 2B locally with Ollama**, orchestrated with **LangChain**, monitored with **LangSmith**, and served through a **Streamlit** chat interface. When Ollama is not available (for example on Streamlit Cloud), the app automatically falls back to a hosted **Groq** model.

🔗 **Live App:**  
https://langchain-gemma-chatbot-sut8wketapk22f2jvzhpt3.streamlit.app/

---
# 📌 Project Overview

Running a language model on your own machine keeps data private and costs nothing per request, but it is hard to debug without visibility into what the model received and returned.

This project builds a complete LLM application to:

- Chat with a locally hosted Gemma 2B model  
- Keep conversation memory across messages  
- Trace every execution in LangSmith  
- Fall back to a cloud model when local hosting is not possible  
- Deploy the chatbot as a web app  
---

## 🚀 Features

- Chat interface with **conversation memory** and **streaming responses**  
- Automatic backend selection: **Ollama (local)** → **Groq (cloud fallback)**  
- Startup health check with clear, friendly error messages  
- Optional **LangSmith tracing** for inputs, outputs, latency and errors  
- Configuration through `.env` (local) or Streamlit Secrets (cloud)  
- One-click **Clear Conversation** and a live message counter  
- Dark theme with a sidebar showing model, provider and monitoring status  

---

## 🎯 Problem Statement

Developers learning LangChain need a simple, working reference that shows how a local LLM, a prompt chain and a monitoring tool fit together in a real application.

This system provides:

> **A local-first AI chatbot with full execution tracing**

Built using:
- Streamlit (user interface)  
- LangChain (prompt → model → output parser chain)  
- Ollama with Gemma 2B (local model)  
- Groq (cloud fallback)  
- LangSmith (monitoring)  

This is an **LLM Application Development Project**.

---

## 📸 Screenshots

### 💬 Chatbot Interface

![Chatbot Home](screenshots/chatbot-home-1.png)

The sidebar shows the active model (**Gemma 2B**), provider (**Ollama**), runtime (**Local**) and LangSmith status, while the main area holds the chat.

### 📈 LangSmith Trace

![LangSmith Trace](screenshots/langsmith-trace-1.png)

Every message appears in LangSmith as a **Gemma-Chat-Execution** run, showing the question, chat history, generated output and the time taken by the model.

---

## 🧠 How It Works

```
User question + chat history
          │
          ▼
  ChatPromptTemplate  ──►  LLM (Ollama Gemma 2B  or  Groq fallback)  ──►  StrOutputParser
          │                                                                     │
          └───────────────  traced in LangSmith  ◄──────────────────────────────┘
                                                                                │
                                                                                ▼
                                                                   Streamed answer in Streamlit
```

### 🔹 Backend Selection

| Situation | Backend used |
|-----------|-------------|
| Ollama reachable and `gemma:2b` installed | Ollama (local) |
| Ollama unavailable and `GROQ_API_KEY` set | Groq (cloud) |
| Neither available | Setup instructions shown, chat disabled |

### 🔹 Monitoring

- Run name: `Gemma-Chat-Execution`  
- Tags: `streamlit`, provider name, `chatbot`  
- Metadata: model, application and project name  

---

## 🗂️ Project Structure

```
1.2-ollama/
├── app.py                      # Streamlit app
├── requirements.txt            # Dependencies for the app
├── requirements-notebooks.txt  # Extra packages for the learning notebook
├── 1.2.1-Simpleapp.ipynb       # Notebook version of the chain
├── .env.example                # Template for settings (no real keys)
├── .streamlit/config.toml      # Dark theme configuration
└── screenshots/                # Working screenshots used in this README
```

---

## 🔧 Configuration

| Variable | Default | Purpose |
|----------|---------|---------|
| `OLLAMA_MODEL` | `gemma:2b` | Model name in Ollama |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Where Ollama is running |
| `GROQ_API_KEY` | – | Enables the Groq fallback |
| `GROQ_MODEL` | `llama-3.1-8b-instant` | Groq model (set one your account can access) |
| `LANGSMITH_API_KEY` | – | Enables tracing |
| `LANGSMITH_TRACING` | `false` | Set `true` to turn tracing on |
| `LANGSMITH_PROJECT` | `LangChain-Gemma-Chatbot` | Project name in LangSmith |

All variables are optional when running locally with Ollama.

---

## Setup Instructions

### 💻 Run Locally (Ollama + Gemma)

1. **Install Ollama** from https://ollama.com and download the model:
   ```bash
   ollama pull gemma:2b
   ```
2. **Clone the repository**:
   ```bash
   git clone https://github.com/AngadiAbhinay01/langchain-gemma-chatbot.git
   cd langchain-gemma-chatbot
   ```
3. **Create a virtual environment:**
   ```commandline
   python -m venv venv
   venv\Scripts\activate
   ```
4. **Install dependencies:**
   ```commandline
   pip install -r requirements.txt
   ```
5. **(Optional) Add your settings:**
   ```commandline
   copy .env.example .env
   ```
6. **Run the Streamlit app:**
   ```commandline
   streamlit run app.py
   ```

Open http://localhost:8501. The sidebar should show **Provider: Ollama**.

### ☁️ Deploy on Streamlit Community Cloud

Ollama cannot run on Streamlit Cloud, so the deployed app uses Groq.

1. Push the repository to GitHub (never commit `.env`).  
2. Open https://share.streamlit.io → **Create app** → select the repo, branch `main` and `app.py`.  
3. In **Advanced settings**, choose **Python 3.12** and paste your secrets:
   ```toml
   GROQ_API_KEY = "your_groq_key"
   GROQ_MODEL = "openai/gpt-oss-20b"

   LANGSMITH_API_KEY = "your_langsmith_key"
   LANGSMITH_TRACING = "true"
   LANGSMITH_PROJECT = "LangChain-Gemma-Chatbot"
   ```
4. Deploy. After changing secrets later, use **Manage app → Reboot app**.

---

## 📈 Viewing Traces in LangSmith

1. Set `LANGSMITH_API_KEY` and `LANGSMITH_TRACING=true`.  
2. Chat with the app.  
3. Open https://smith.langchain.com → **Tracing** → your project.  
4. Click a **Gemma-Chat-Execution** run to inspect the prompt, response and latency.  

---

## 🛠 Tech Stack

- **Python 3.10+** – Core programming language  
- **Streamlit** – Chat interface and deployment  
- **LangChain** – Prompt templates, chains and output parsing  
- **Ollama** – Local model runtime  
- **Gemma 2B** – Open-source language model by Google  
- **Groq** – Hosted model used as cloud fallback  
- **LangSmith** – Tracing and monitoring  
- **python-dotenv** – Environment variable management  
- **Jupyter Notebook** – Experimentation with the chain  

---

## 🩺 Troubleshooting

| Problem | Fix |
|---------|-----|
| `[Errno 111] Connection refused` | Ollama is not running on that machine. Start it locally, or add `GROQ_API_KEY` on the cloud. |
| Model `gemma:2b` is not installed | Run `ollama pull gemma:2b`. |
| Groq `model_not_found` (404) | Set `GROQ_MODEL` to a model your account can use. |
| "LangSmith Tracing Disabled" | Check both `LANGSMITH_API_KEY` and `LANGSMITH_TRACING=true`. |
| GitHub blocks the push for secrets | Keep keys in `.env` or Streamlit Secrets, never in committed files such as `.env.example`. |

---

## 💡 Key Learnings

- A local LLM and a cloud LLM can share one LangChain chain with only the model swapped  
- Tracing makes LLM behaviour visible, including inputs, outputs and latency  
- Streamlit Cloud cannot host Ollama, so deployment needs a fallback or a remote server  
- Health checks give users clear errors instead of crashes  
- API keys belong in environment variables or secrets, never in committed files  
- Streaming responses make small local models feel faster  

---

## 🔮 Future Enhancements

- Model selector in the sidebar to switch between Gemma, Llama and other models  
- Retrieval-Augmented Generation (RAG) over uploaded PDFs  
- Persistent chat history with a database  
- Token usage and cost tracking dashboard  
- Dockerised setup running Streamlit and Ollama together  
- Authentication for multi-user deployment  
- Prompt templates the user can edit in the interface  

---

## 👨‍💻 Author

**Abhinay Angadi**  

📧 Email: angadiabhinay2001@gmail.com  
💼 LinkedIn: https://linkedin.com/in/abhinay-angadi-541004159  
💻 GitHub: https://github.com/AngadiAbhinay01

---
---

## ⭐ If You Found This Project Helpful

If you found this project useful or insightful, please consider giving it a ⭐ on GitHub.  
Your support helps increase visibility and encourages further improvements!

---

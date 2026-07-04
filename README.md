# Simple Chatbot — Streamlit + FastAPI + LangChain + OpenAI

A ChatGPT-style chatbot split into **two separate services**, each with its own
Dockerfile:

```
simple_app/
├── backend/              # FastAPI REST API
│   ├── app.py            #   POST /chat -> LangChain -> OpenAI
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/             # Streamlit chat UI
│   ├── streamlit_app.py  #   calls the backend /chat endpoint
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml    # runs both together
└── .env.example          # OPENAI_API_KEY for compose
```

**Flow:** Streamlit UI → HTTP POST `/chat` → FastAPI backend → LangChain
`ChatOpenAI` → OpenAI → answer flows back and is shown in the chat.

---

## Option A — Run with Docker (both services at once)

1. Copy the env template and add your key:

   ```powershell
   copy .env.example .env
   ```

   Edit `.env` and set `OPENAI_API_KEY` (get one at
   https://platform.openai.com/api-keys).

2. Build and start:

   ```powershell
   docker compose up --build
   ```

3. Open the UI at **http://localhost:8501**
   (the API is at http://localhost:8000, docs at http://localhost:8000/docs).

Stop with `Ctrl+C`, or `docker compose down`.

---

## Option B — Run locally without Docker

Open **two terminals**.

**Terminal 1 — backend:**

```powershell
cd backend
pip install -r requirements.txt
copy .env.example .env       # then edit .env and add your OPENAI_API_KEY
uvicorn app:app --reload --port 8000
```

**Terminal 2 — frontend:**

```powershell
cd frontend
pip install -r requirements.txt
streamlit run streamlit_app.py
```

The frontend defaults to `http://localhost:8000` for the backend. Override with
the `BACKEND_URL` environment variable if needed.

---

## Notes

- Default model is `gpt-4o-mini` (cheap + fast). Change `OPENAI_MODEL` to use
  `gpt-4o` or another model.
- Conversation history is kept in the Streamlit session and sent with each
  request, so the bot remembers earlier turns.
- Never commit your real `.env` — it holds your secret key.

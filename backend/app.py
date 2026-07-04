"""Backend API: FastAPI + LangChain -> OpenAI.

Exposes POST /chat which takes a user question (plus optional history)
and returns the model's answer.
"""

import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

load_dotenv()

app = FastAPI(title="Simple Chatbot API")

# Allow the Streamlit frontend (different origin) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# LangChain chat model. Reads OPENAI_API_KEY from the environment.
llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
    temperature=0.7,
)

SYSTEM_PROMPT = "You are a helpful, friendly assistant. Answer clearly and concisely."


class Turn(BaseModel):
    role: str          # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[Turn] = []


class ChatResponse(BaseModel):
    answer: str


@app.get("/health")
def health():
    """Simple health check used by Docker / uptime probes."""
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """Send the question (with context) to OpenAI via LangChain and return the answer."""
    user_message = req.message.strip()
    if not user_message:
        return ChatResponse(answer="Please enter a question.")

    # Rebuild the conversation so the model has context.
    messages = [SystemMessage(content=SYSTEM_PROMPT)]
    for turn in req.history:
        if turn.role == "user":
            messages.append(HumanMessage(content=turn.content))
        elif turn.role == "assistant":
            messages.append(AIMessage(content=turn.content))
    messages.append(HumanMessage(content=user_message))

    try:
        response = llm.invoke(messages)
    except Exception as exc:
        # Return a clean message the UI can display instead of a raw 500.
        raise HTTPException(status_code=502, detail=f"OpenAI request failed: {exc}")
    return ChatResponse(answer=response.content)

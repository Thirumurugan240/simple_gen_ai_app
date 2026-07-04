"""Frontend: Streamlit chat UI that calls the backend API."""

import os

import requests
import streamlit as st

# Where the backend lives. In docker-compose this is http://backend:8000.
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="Simple Chatbot", page_icon="🤖")
st.title("🤖 Simple Chatbot")
st.caption("Streamlit frontend · FastAPI + LangChain + OpenAI backend")

# Keep the conversation across reruns.
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar: clear the conversation.
with st.sidebar:
    if st.button("🗑️ Clear chat"):
        st.session_state.messages = []
        st.rerun()

# Render the conversation so far.
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input at the bottom.
if prompt := st.chat_input("Ask me anything…"):
    # Show and store the user's message.
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Ask the backend for an answer.
    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                res = requests.post(
                    f"{BACKEND_URL}/chat",
                    json={
                        "message": prompt,
                        # Send everything except the message we just added.
                        "history": st.session_state.messages[:-1],
                    },
                    timeout=60,
                )
                if res.status_code >= 400:
                    detail = res.json().get("detail", res.text)
                    answer = f"⚠️ {detail}"
                else:
                    answer = res.json().get("answer", "(no answer)")
            except Exception as exc:
                answer = f"⚠️ Could not reach the backend: {exc}"

        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})

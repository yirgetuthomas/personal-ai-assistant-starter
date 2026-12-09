"""Your personal AI assistant.

Run it from the terminal:
    streamlit run streamlit_app.py
"""

import os

import openai
import streamlit as st
from dotenv import load_dotenv

import assistant

# ---------- Part 1: the personality ----------
# Change these to make the assistant your own.
TITLE = "💍 Vowly AI"
# ---------- Settings ----------
MODEL = "google/gemma-4-26b-a4b-it:floor"
MAX_REPLY_TOKENS = 300  # the longest reply allowed, in tokens
MAX_MESSAGES = 20  # the most messages one visitor can send in a chat

# On your Codespace, the key comes from .env. Once deployed, it comes
# from the app's secrets. Either way, it never appears in this file.
load_dotenv()
client = openai.OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)

st.title(TITLE)

# ---------- Part 2: this chat's history ----------
# The model remembers nothing between calls, so the app keeps the whole
# conversation here and sends all of it every time.
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])

messages_sent = len([m for m in st.session_state.messages if m["role"] == "user"])
if messages_sent >= MAX_MESSAGES:
    st.info("You've reached the message limit for this chat. Thanks for trying it out!")
    st.stop()

# ---------- Part 3: the call ----------
# The system prompt and the call to the model are in assistant.py.
st.session_state.setdefault("input_tokens", 0)
st.session_state.setdefault("output_tokens", 0)
cost_box = st.sidebar.empty()


def show_cost():
    """Show what this chat has used so far, in the sidebar."""
    dollars = assistant.estimate_cost(
        st.session_state.input_tokens,
        st.session_state.output_tokens,
    )
    cost_box.caption(
        f"This chat so far: {st.session_state.input_tokens:,} tokens in, "
        f"{st.session_state.output_tokens:,} tokens out. "
        f"About ${dollars:.5f}."
    )


show_cost()

user_text = st.chat_input("Let's plan your big day...")
if user_text:
    st.session_state.messages.append({"role": "user", "content": user_text})
    st.chat_message("user").write(user_text)

    try:
        if assistant.STREAM_REPLIES:
            usage = {"input_tokens": 0, "output_tokens": 0}
            reply = st.chat_message("assistant").write_stream(
                assistant.stream_reply(st.session_state.messages, usage)
            )
            reply = reply or "(The model sent back an empty reply.)"
        else:
            reply, usage = assistant.get_reply_with_usage(st.session_state.messages)
            st.chat_message("assistant").write(reply)
    except openai.APIError:
        # Every try failed, or the problem is one a retry can't fix, like a
        # wrong key. The visitor gets a friendly message. The real error is
        # in the terminal and in the log file, for you.
        st.session_state.messages.pop()  # forget the message that didn't get a reply
        st.warning("I can't answer right now. Please send your message again in a minute.")
        st.stop()

    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.session_state.input_tokens += usage["input_tokens"]
    st.session_state.output_tokens += usage["output_tokens"]
    show_cost()

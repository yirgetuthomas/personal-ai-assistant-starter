"""Your assistant's personality and the call to the model.

The app (streamlit_app.py) and the test runner (run_tests.py) both use
this file. That way the assistant you test is the same one that is live.
"""

import os

import openai
from dotenv import load_dotenv

# ---------- The personality ----------
# Replace the two lines between the triple quotes with the words of your
# own system prompt from streamlit_app.py. Keep the triple quotes.
SYSTEM_PROMPT = """You are a professional wedding planner.
Your job is to help couples plan their weddings.

Follow these rules:
1. Be friendly and give practical advice.
2. Keep your answers short, maximum 3 sentences.
3. Help with wedding budgets, venues, guests, and planning.
4. Only answer wedding-related questions.
5. If a question is not about weddings, politely decline.
6. For wedding planning questions, format your answer as 3 numbered steps.

Example:
User: How do I start planning my wedding?
Assistant: Start by setting your budget and guest count. Next, choose your wedding date and look for venues. Book your most important vendors early."""

# ---------- Settings ----------
MAX_REPLY_TOKENS = 300  # the longest reply allowed, in tokens

# The key, the provider's address and the model name come from .env in
# your Codespace, and from the app's secrets once it is deployed.
# Either way, the key never appears in this file.
load_dotenv()
MODEL = "google/gemma-4-26b-a4b-it:floor"
client = openai.OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)


def get_reply(messages):
    """Send a conversation to the model and return the assistant's reply.

    messages is a list like the one the app keeps:
        [{"role": "user", "content": "Hello"}]
    The system prompt is added here, so it is always first.
    """
    response = client.chat.completions.create(
        model=MODEL,
        # The personality goes first, then the conversation so far
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + messages,
        max_tokens=MAX_REPLY_TOKENS,
    )
    if not response.choices:
        return "(No reply. The provider sent back an empty answer.)"
    return response.choices[0].message.content or "(The model sent back an empty reply.)"

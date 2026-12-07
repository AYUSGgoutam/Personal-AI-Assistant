import os
import streamlit as st
from groq import Groq, RateLimitError
from dotenv import load_dotenv

load_dotenv(override=True)


QUICK_PROMPTS = {
    "Practice Python": "Give me a beginner-friendly Python exercise with a hint.",
    "Learn SQL": "Explain SQL joins with two small example tables.",
    "Explore AI / ML": "Explain training and inference with a simple example.",
}

CHAT_STYLE = """
<style>
[data-testid="stMainBlockContainer"] {
    max-width: 58rem;
    padding-top: 3.5rem;
}
.assistant-hero {
    position: relative;
    isolation: isolate;
    overflow: hidden;
    padding: clamp(1.5rem, 4vw, 2.5rem);
    border: 1px solid #565a96;
    border-radius: 1.5rem;
    background: radial-gradient(ellipse at top right, #3d428c, transparent 66%),
        linear-gradient(135deg, #10162d, #20254f);
    color: #f6f7ff;
    box-shadow: 0 12px 32px #090d262e;
}
.assistant-hero::after {
    content: "";
    position: absolute;
    z-index: -1;
    right: -5rem;
    top: -13rem;
    width: 25rem;
    height: 25rem;
    border-radius: 50%;
    border: 1px solid #cdd0ff35;
    box-shadow: 0 0 0 2rem #cdd0ff12, 0 0 0 4rem #cdd0ff0c;
}
.assistant-hero h1 {
    margin: .6rem 0 .65rem;
    padding: 0;
    color: inherit;
    font-size: clamp(1.9rem, 5vw, 3.25rem);
    line-height: 1.1;
    letter-spacing: -.045em;
}
.assistant-hero p { margin: 0; color: #dbe0ff; }
.assistant-hero .assistant-provider {
    display: inline-flex;
    padding: .25rem .65rem;
    border: 1px solid #bfc6ff4d;
    border-radius: 999px;
    background: #bfc6ff14;
    color: #e2e5ff;
    font-size: .8rem;
    font-weight: 650;
}
.st-key-clear_chat { display: flex; justify-content: flex-end; }
.st-key-prompt_cards [data-testid="stButton"] button {
    min-height: 3.25rem;
    border-color: #8d8be878;
    border-radius: .85rem;
}
.st-key-prompt_cards [data-testid="stButton"] button:hover {
    border-color: #9694fb;
    background: #818cf822;
    color: inherit;
}
.st-key-conversation [data-testid="stChatMessage"] {
    border: 1px solid #818cf833;
    border-radius: 1rem;
}
@media (max-width: 640px) {
    [data-testid="stMainBlockContainer"] { padding-top: 2.5rem; }
    .assistant-hero { border-radius: 1.15rem; }
}
</style>
"""


def render_chatbot():
    st.html(
        CHAT_STYLE + """
        <header class="assistant-hero">
            <p class="assistant-provider">Powered by Groq AI</p>
            <h1>AI Assistance</h1>
            <p>Get help with Python, SQL, and AI in simple Hinglish.</p>
        </header>
        """,
    )

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

    if not api_key:
        st.error("GROQ_API_KEY not found in .env file")
        return

    client = Groq(api_key=api_key, max_retries=2)

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    history = st.session_state.chat_history
    heading, actions = st.columns([3, 2], vertical_alignment="center")
    heading.subheader("Conversation")
    if actions.button("Clear Chat", icon=":material/delete_sweep:", key="clear_chat") and history:
        history.clear()
        st.rerun()

    selected_prompt = None
    empty_state = st.empty()
    if not history:
        with empty_state.container(key="prompt_cards", border=True):
            st.markdown("**Try a prompt**")
            columns = st.columns(len(QUICK_PROMPTS))
            for column, (label, prompt) in zip(columns, QUICK_PROMPTS.items()):
                if column.button(label, width="stretch"):
                    selected_prompt = prompt

    conversation = st.container(key="conversation")
    with conversation:
        for msg in history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    user_input = st.chat_input("Ask anything…") or selected_prompt
    if user_input:
        empty_state.empty()
        history.append({
            "role": "user",
            "content": user_input
        })

        with conversation.chat_message("user"):
            st.markdown(user_input)

        messages = [{
            "role": "system",
            "content": (
                "You are AI Assistance. Help with Python, SQL, "
                "and AI/ML. "
                "Explain in simple Hinglish."
            )
        }]

        messages.extend(history[-8:])

        try:
            with conversation.chat_message("assistant"):
                stream = client.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=0.5,
                    max_tokens=700,
                    stream=True
                )

                answer = st.write_stream(
                    chunk.choices[0].delta.content
                    for chunk in stream
                    if chunk.choices
                    and chunk.choices[0].delta.content
                )

            history.append({
                "role": "assistant",
                "content": answer
            })

        except RateLimitError:
            st.error("Groq rate limit reached. Please wait and try again.")

        except Exception as e:
            st.error(f"Groq API Error: {e}")


import json
import os
import streamlit as st
from dotenv import load_dotenv

from agent import make_client, run_agent

load_dotenv() 

DEFAULT_SYSTEM_PROMPT = (
    "you are a helpful store assistant. Use the tools when they help: "
    "lookup_product for anything about products, prices or stock; "
    "calculator for any arithmetic; get_current_datetime for the date or time. "
    "Never invent product data."
)
MODEL = os.getenv("LLM_MODEL", "gemini-3.8-flash")

st.set_page_config(page_title="Chat Agent", page_icon="🤖")
st.title("🤖 Chat Agent")

# --- Sidebarr ---------------------------------
with st.sidebar:
    st.header("Settings")
    system_prompt = st.text_area("System prompt", DEFAULT_SYSTEM_PROMPT, height=180)
    temperature = st.slider("Temperature", 0.0, 1.0, 0.3, 0.05)
    max_tokens = st.number_input("Max tokens", min_value=64, max_value=4096,
                                 value=1024, step=64)
    st.caption(f"Model: `{MODEL}`")
    if st.button("New conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# --- history: -----------
if "messages" not in st.session_state:
    st.session_state.messages = []
messages = st.session_state.messages

if messages and messages[0]["role"] == "system":
    messages[0]["content"] = system_prompt
else:
    messages.insert(0, {"role": "system", "content": system_prompt})


def show_message(m: dict, tool_results: dict) -> None:
    if m["role"] == "user":
        st.chat_message("user").write(m["content"])
    elif m["role"] == "assistant":
        with st.chat_message("assistant"):
            for call in m.get("tool_calls", []):
                name = call["function"]["name"]
                with st.expander(f"🔧 used tool: {name}"):
                    st.code(f"arguments: {call['function']['arguments']}\n"
                            f"result:    {tool_results.get(call['id'], '')}",
                            language="json")
            if m["content"]:
                st.write(m["content"])


def draw_history() -> None:
    tool_results = {m["tool_call_id"]: m["content"]
                    for m in messages if m["role"] == "tool"}
    for m in messages:
        show_message(m, tool_results)


draw_history()

# --- New user inputt --------------------------------------------------------
if prompt := st.chat_input("Ask about products, prices, math, or the date..."):
    messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)
    start = len(messages)
    try:
        with st.spinner("Thinking..."):
            run_agent(make_client(), MODEL, messages, temperature, int(max_tokens))
    except Exception as e:
        messages.pop()
        st.error(f"Request failed: {e}")
        st.stop()
    tool_results = {m["tool_call_id"]: m["content"]
                    for m in messages[start:] if m["role"] == "tool"}
    for m in messages[start:]:
        show_message(m, tool_results)

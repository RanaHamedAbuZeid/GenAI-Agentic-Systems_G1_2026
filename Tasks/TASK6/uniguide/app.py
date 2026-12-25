"""Step 5 - Streamlit interface for UniGuide (Emma, the Academic Advisor).

Run:  streamlit run app.py
"""

from pathlib import Path

import streamlit as st

from agent import SYSTEM_PROMPT, new_conversation, run_agent
from rag.chunking import chunk_blocks
from rag.document_loader import load_docx
from rag.retrieval import build_index, index_exists, load_index

SAMPLE_DOC = Path(__file__).parent / "data" / "UniGuide_Computer_Science_Student_Guide_Sample.docx"

st.set_page_config(page_title="UniGuide - Academic Advisor", page_icon="🎓")


def index_document(file, name: str):
    """RAG pipeline: extract -> chunk -> embed -> store."""
    blocks = load_docx(file)
    chunks = chunk_blocks(blocks, source=name)
    return build_index(chunks)


# ---------- session state ----------
if "system_prompt" not in st.session_state:
    st.session_state.system_prompt = SYSTEM_PROMPT
if "messages" not in st.session_state:                 # what is sent to the LLM
    st.session_state.messages = new_conversation(st.session_state.system_prompt)
if "display" not in st.session_state:                  # what is shown on screen
    st.session_state.display = []

# ---------- sidebar ----------
with st.sidebar:
    st.title("🎓 UniGuide")

    st.subheader("Model settings")
    st.session_state.system_prompt = st.text_area("System prompt", st.session_state.system_prompt, height=220)
    temperature = st.slider("Temperature", 0.0, 1.0, 0.2, 0.1)
    max_tokens = st.number_input("Max output tokens", 128, 8192, 1024, 128)

    st.divider()
    st.subheader("Knowledge base")
    uploaded = st.file_uploader("Upload a university document (.docx)", type=["docx"])
    if uploaded and st.button("Index uploaded document"):
        try:
            with st.spinner("Extracting, chunking and embedding..."):
                n = index_document(uploaded, uploaded.name)
            st.success(f"Indexed {n} chunks from {uploaded.name}")
        except Exception as error:
            st.error(f"Indexing failed: {error}")
    if st.button("Use sample Student Guide"):
        try:
            with st.spinner("Indexing the sample guide..."):
                n = index_document(SAMPLE_DOC, SAMPLE_DOC.name)
            st.success(f"Indexed {n} chunks from the sample guide")
        except Exception as error:
            st.error(f"Indexing failed: {error}")

    if index_exists():
        _, chunks = load_index()
        st.caption(f"✅ {len(chunks)} chunks indexed from: {chunks[0]['source']}")
        with st.expander("Show chunks"):
            for c in chunks:
                st.markdown(f"**[{c['id']}] {c['section']}**")
                st.text(c["text"])
    else:
        st.warning("No document indexed yet.")

    st.divider()
    if st.button("🔄 New Conversation", use_container_width=True):
        st.session_state.messages = new_conversation(st.session_state.system_prompt)
        st.session_state.display = []
        st.rerun()

# ---------- main chat ----------
st.title("UniGuide – Academic Advisor")
st.caption("Hi, I'm Emma 👋 Ask me about policies, courses, prerequisites, or your GPA.")

for item in st.session_state.display:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])
        if item.get("sources"):
            st.caption("📄 Retrieved from: " + "; ".join(item["sources"]))
        if item.get("tool_calls"):
            with st.expander("🔧 Tools used"):
                for t in item["tool_calls"]:
                    st.markdown(f"**{t['tool']}** `{t['arguments']}`")
                    st.code(t["result"][:1500], language="json")

question = st.chat_input("Type your question...")
if question:
    st.session_state.messages[0]["content"] = st.session_state.system_prompt   # apply sidebar edits
    st.session_state.messages.append({"role": "user", "content": question})
    st.session_state.display.append({"role": "user", "content": question})

    try:
        with st.spinner("Emma is thinking..."):
            result = run_agent(st.session_state.messages, temperature, int(max_tokens))
        st.session_state.display.append({"role": "assistant", "content": result["answer"],
                                         "sources": result["sources"], "tool_calls": result["tool_calls"]})
    except Exception as error:
        st.session_state.messages.pop()          # drop the failed question from the LLM history
        st.session_state.display.append({"role": "assistant", "content": f"⚠️ Error: {error}"})
    st.rerun()

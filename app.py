"""Step 7/8 — Streamlit web UI for the RAG system.

Run: streamlit run app.py
"""
import streamlit as st

from src import config
from src.rag import RAGPipeline

st.set_page_config(page_title="QA Interview Coach (RAG)", page_icon="🧪", layout="wide")


@st.cache_resource
def get_pipeline() -> RAGPipeline:
    return RAGPipeline()


pipeline = get_pipeline()

# ---------- Sidebar: settings ----------
with st.sidebar:
    st.header("⚙️ Settings")
    use_rag = st.toggle("Use RAG (knowledge base)", value=True,
                        help="Turn off to see how the plain LLM answers without our dataset")
    top_k = st.slider("Top-K documents", 1, 10, config.TOP_K)
    min_score = st.slider("Minimum similarity score", 0.0, 1.0, config.MIN_SCORE, 0.05)
    topic = st.selectbox("Topic filter", ["(all topics)"] + pipeline.store.topics())
    topic = None if topic == "(all topics)" else topic

    chunks, docs = pipeline.store.stats()
    st.caption(f"📚 DB: {chunks} chunks from {docs} documents")
    st.caption(f"🧠 LLM: {config.CHAT_MODEL}")
    st.caption(f"🔢 Embeddings: {config.EMBEDDING_MODEL} ({config.EMBEDDING_DIM}d)")
    if st.button("🗑️ Clear chat"):
        st.session_state.messages = []
        st.rerun()

st.title("🧪 QA Interview Coach")
st.caption("RAG assistant: QA theory for interviews + internal QA rules of JamiPay (fictional company)")

if "messages" not in st.session_state:
    st.session_state.messages = []


def show_sources(hits):
    if not hits:
        st.info("No relevant documents found in the knowledge base.")
        return
    with st.expander(f"📎 Retrieved documents ({len(hits)})"):
        for i, h in enumerate(hits, start=1):
            st.markdown(f"**[{i}] {h.title} → {h.section}**  \n"
                        f"topic: `{h.topic}` · similarity: `{h.score:.3f}`")
            st.text(h.content[:600] + ("..." if len(h.content) > 600 else ""))


# ---------- Chat history ----------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and msg.get("rag"):
            show_sources(msg.get("hits", []))

# ---------- New question ----------
if question := st.chat_input("Ask about QA or JamiPay processes..."):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages[:-1]]
    with st.chat_message("assistant"):
        with st.spinner("Searching the knowledge base..." if use_rag else "Thinking..."):
            stream, hits = pipeline.answer_stream(
                question, use_rag=use_rag, history=history,
                top_k=top_k, topic=topic, min_score=min_score,
            )
        answer = st.write_stream(stream)
        if use_rag:
            show_sources(hits)

    st.session_state.messages.append({"role": "assistant", "content": answer, "rag": use_rag, "hits": hits})

import streamlit as st
import requests

API_URL = "http://localhost:5000"

st.set_page_config(
    page_title="LegalGist",
    page_icon="⚖️",
    layout="centered"
)

st.title("⚖️ LegalGist")
st.caption("AI-powered Legal Document Analyser — Upload a PDF and ask questions.")

if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "doc_id" not in st.session_state:
    st.session_state.doc_id = None
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("📄 Upload Document")

    uploaded_file = st.file_uploader("Choose a legal PDF", type=["pdf"])

    if uploaded_file:
        if st.button("🚀 Upload & Index", use_container_width=True):
            with st.spinner("Extracting text and building index..."):
                try:
                    response = requests.post(
                        f"{API_URL}/upload",
                        files={"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                    )
                    data = response.json()

                    if response.status_code == 200:
                        st.session_state.session_id = data["session_id"]
                        st.session_state.doc_id = data["doc_id"]
                        st.session_state.messages = []
                        st.success("Document indexed!")
                        st.info(f"📦 Chunks: {data['total_chunks']}")
                    else:
                        st.error(f"Error: {data.get('error', 'Unknown error')}")

                except Exception as e:
                    st.error(f"Could not connect to API: {e}")

    st.divider()

    if st.session_state.session_id:
        st.success("✅ Document loaded")
        st.code(f"Session:\n{st.session_state.session_id[:8]}...", language=None)
        st.caption(f"📄 {st.session_state.doc_id}")

        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    else:
        st.warning("No document uploaded yet.")

    st.divider()
    st.caption("Built with Flask · FAISS · Gemini · Supabase")

if not st.session_state.session_id:
    st.info("👈 Upload a legal PDF from the sidebar to get started.")
    st.stop()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

question = st.chat_input("Ask a question about the document...")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("Analysing document..."):
            try:
                response = requests.post(
                    f"{API_URL}/ask",
                    json={
                        "session_id": st.session_state.session_id,
                        "question": question
                    }
                )
                data = response.json()

                if response.status_code == 200:
                    answer = data["answer"]
                    st.write(answer)
                    st.caption(f"🔍 Chunks used: {data['chunks_used']}  |  💬 History turns: {data['history_turns']}")
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                else:
                    err = data.get("error", "Unknown error")
                    st.error(f"Error: {err}")

            except Exception as e:
                st.error(f"Could not connect to API: {e}")

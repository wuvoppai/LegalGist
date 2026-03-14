from flask import Flask, request, jsonify
from app.parser import extract_text_from_pdf, chunk_text
from app.vectorstore import build_faiss_index, retrieve_relevent_chunks
from app.qa import answer_question
from app.database import create_session, get_session, save_message, get_conversation_history
import os

app = Flask(__name__)

index_store = {}


@app.route("/", methods=["GET"])
def root():
    return jsonify({
        "message": "LegalGist API is running.",
        "endpoints": {
            "POST /upload": "Upload a legal PDF — returns session_id",
            "POST /ask":    "Ask a question — send session_id + question",
            "GET /history/<session_id>": "Get full conversation history"
        }
    })


@app.route("/upload", methods=["POST"])
def upload_document():
    if "file" not in request.files:
        return jsonify({"error": "No file provided. Send PDF as 'file' field."}), 400

    file = request.files["file"]
    if not file.filename.endswith(".pdf"):
        return jsonify({"error": "Only PDF files are supported."}), 400

    try:
        pdf_bytes = file.read()
        text = extract_text_from_pdf(pdf_bytes)

        if not text.strip():
            return jsonify({"error": "Could not extract text from the document."}), 422

        chunks = chunk_text(text, chunk_size=800, overlap=150)
        index, stored_chunks = build_faiss_index(chunks)

        doc_id = file.filename.replace(" ", "_")
        index_store[doc_id] = {"index": index, "chunks": stored_chunks}

        session_id = create_session(doc_id)

        return jsonify({
            "message": "Document uploaded and indexed successfully.",
            "session_id": session_id,
            "doc_id": doc_id,
            "total_chunks": len(chunks)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/ask", methods=["POST"])
def ask_question():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Send JSON body with session_id and question."}), 400

    session_id = data.get("session_id")
    question = data.get("question")

    if not session_id or not question:
        return jsonify({"error": "Both 'session_id' and 'question' are required."}), 400

    session = get_session(session_id)
    if not session:
        return jsonify({"error": f"Session '{session_id}' not found. Upload a document first."}), 404

    doc_id = session["doc_id"]

    if doc_id not in index_store:
        return jsonify({
            "error": "Document index not found in memory. Please re-upload the document.",
            "doc_id": doc_id
        }), 404

    try:
        store = index_store[doc_id]
        relevant_chunks = retrieve_relevent_chunks(
            question, store["index"], store["chunks"], top_k=5
        )

        history = get_conversation_history(session_id, limit=10)
        save_message(session_id, "user", question)
        answer = answer_question(question, relevant_chunks, history)
        save_message(session_id, "assistant", answer)

        return jsonify({
            "session_id": session_id,
            "question": question,
            "answer": answer,
            "chunks_used": len(relevant_chunks),
            "history_turns": len(history)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/history/<session_id>", methods=["GET"])
def get_history(session_id: str):
    session = get_session(session_id)
    if not session:
        return jsonify({"error": "Session not found."}), 404

    history = get_conversation_history(session_id, limit=100)
    return jsonify({
        "session_id": session_id,
        "doc_id": session["doc_id"],
        "created_at": session["created_at"],
        "messages": history,
        "total_messages": len(history)
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

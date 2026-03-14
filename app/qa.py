from google import genai
import os
from typing import List, Dict


def get_client():
    return genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def answer_question(
    question: str,
    context_chunks: List[str],
    conversation_history: List[Dict]
) -> str:
    client = get_client()
    context = "\n\n---\n\n".join(context_chunks)

    history_text = ""
    if conversation_history:
        history_text = "\n\nPREVIOUS CONVERSATION:\n"
        for msg in conversation_history:
            role = "User" if msg["role"] == "user" else "Assistant"
            history_text += f"{role}: {msg['content']}\n"

    prompt = f"""You are a legal expert who explains complex legal documents in simple, easy-to-understand language for everyday people.

Using ONLY the document context below, answer the question in plain English — avoid legal jargon, use simple words, and explain as if talking to someone with no legal background.
If the answer is not found in the context, say "This information is not available in the provided document."
If the question refers to something from the previous conversation, use that context too.

DOCUMENT CONTEXT:
{context}
{history_text}
CURRENT QUESTION:
{question}

Answer in simple layman terms — short sentences, easy words, no copy-pasting from the document.
"""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return response.text.strip()
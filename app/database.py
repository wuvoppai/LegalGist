from supabase import create_client, Client
import os
from typing import List, Dict


def get_client() -> Client:
    return create_client(
        os.getenv("SUPABASE_URL"),
        os.getenv("SUPABASE_KEY")
    )


def create_session(doc_id: str) -> str:
    result = get_client().table("sessions").insert({"doc_id": doc_id}).execute()
    return result.data[0]["session_id"]


def get_session(session_id: str) -> dict | None:
    result = get_client().table("sessions").select("*").eq("session_id", session_id).execute()
    return result.data[0] if result.data else None


def save_message(session_id: str, role: str, content: str):
    get_client().table("messages").insert({
        "session_id": session_id,
        "role": role,
        "content": content
    }).execute()


def get_conversation_history(session_id: str, limit: int = 10) -> List[Dict]:
    result = (
        get_client().table("messages")
        .select("role, content, created_at")
        .eq("session_id", session_id)
        .order("created_at", desc=False)
        .limit(limit)
        .execute()
    )
    return [{"role": m["role"], "content": m["content"]} for m in result.data]

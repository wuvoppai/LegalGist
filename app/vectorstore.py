import faiss
import numpy as np
from google import genai
from google.genai.types import EmbedContentConfig
import os
from typing import List

EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIM = 3072


def get_client():
    return genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def get_embeddings(texts: List[str]) -> np.ndarray:
    client = get_client()
    embeddings = []
    for text in texts:
        result = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=text,
            config=EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT")
        )
        embeddings.append(result.embeddings[0].values)
    return np.array(embeddings, dtype=np.float32)


def build_faiss_index(chunks: List[str]):
    embeddings = get_embeddings(chunks)
    index = faiss.IndexFlatL2(EMBEDDING_DIM)
    index.add(embeddings)
    return index, chunks


def retrieve_relevent_chunks(query: str, index, chunks: List[str], top_k: int = 5) -> List[str]:
    client = get_client()
    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=query,
        config=EmbedContentConfig(task_type="RETRIEVAL_QUERY")
    )
    query_embedding = np.array([result.embeddings[0].values], dtype=np.float32)
    distances, indices = index.search(query_embedding, top_k)
    return [chunks[i] for i in indices[0] if i < len(chunks)]
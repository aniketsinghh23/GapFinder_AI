import hashlib
import json
import os
import re
from typing import List, Dict, Optional, Generator

import numpy as np
from groq import Groq

from models.document import Document, DocumentChunk

_embedder = None
_embedder_failed = False


def _get_sentence_transformer():
    """Lazily load SentenceTransformer if available and cached/online."""
    global _embedder, _embedder_failed
    if _embedder is not None:
        return _embedder
    if _embedder_failed:
        return None
    try:
        from sentence_transformers import SentenceTransformer

        _embedder = SentenceTransformer("all-MiniLM-L6-v2")
        return _embedder
    except Exception:
        _embedder_failed = True
        return None


def _hashed_embedding(text: str, dim: int = 128) -> List[float]:
    """Deterministic lightweight NumPy embedding fallback when offline."""
    vec = np.zeros(dim, dtype=np.float32)
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    if not tokens:
        return vec.tolist()
    for tok in tokens:
        digest = hashlib.md5(tok.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:4], "little") % dim
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vec[idx] += sign
    norm = np.linalg.norm(vec)
    if norm > 0:
        vec = vec / norm
    return vec.tolist()


def embed_text(text: str) -> List[float]:
    """Generate a normalized semantic embedding vector for text."""
    model = _get_sentence_transformer()
    if model is not None:
        try:
            vec = model.encode(text, normalize_embeddings=True)
            return vec.tolist()
        except Exception:
            pass
    return _hashed_embedding(text)


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Compute cosine similarity between two NumPy vectors."""
    if a.shape != b.shape:
        return 0.0
    denom = float(np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0.0:
        return 0.0
    return float(np.dot(a, b) / denom)


def retrieve_relevant_chunks(
    user_id: int,
    query: str,
    top_k: int = 4,
    subject: Optional[str] = None,
) -> List[Dict]:
    """Retrieve the top-k semantically similar chunks for a user query."""
    q_vec = np.array(embed_text(query), dtype=np.float32)
    q = DocumentChunk.query.join(Document).filter(DocumentChunk.user_id == user_id)
    if subject:
        q = q.filter(Document.subject.ilike(f"%{subject}%"))
    chunks = q.all()
    if not chunks and subject:
        chunks = DocumentChunk.query.join(Document).filter(DocumentChunk.user_id == user_id).all()

    scored = []
    for ch in chunks:
        if ch.embedding_json:
            c_vec = np.array(json.loads(ch.embedding_json), dtype=np.float32)
        else:
            c_vec = np.array(embed_text(ch.content), dtype=np.float32)
        score = cosine_similarity(q_vec, c_vec)
        # Small lexical boost for exact keyword overlap
        query_terms = set(re.findall(r"[a-z0-9]+", query.lower()))
        chunk_terms = set(re.findall(r"[a-z0-9]+", ch.content.lower()))
        if query_terms:
            score += 0.15 * (len(query_terms & chunk_terms) / len(query_terms))
        scored.append(
            (
                score,
                {
                    "id": ch.id,
                    "document_id": ch.document_id,
                    "document_title": ch.document.title if ch.document else "Study Material",
                    "subject": ch.document.subject if ch.document else "General",
                    "page_number": ch.page_number,
                    "section_title": ch.section_title,
                    "content": ch.content,
                    "score": round(score, 4),
                },
            )
        )

    scored.sort(key=lambda item: item[0], reverse=True)
    return [item[1] for item in scored[:top_k]]


GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


def get_groq_client() -> Optional[Groq]:
    """Return a configured Groq client if GROQ_API_KEY is present."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key or api_key == "your_groq_api_key":
        return None
    return Groq(api_key=api_key)


def generate_json_with_groq(system_prompt: str, user_prompt: str) -> Optional[dict]:
    """Call Groq LLM expecting a JSON response; returns None if unavailable."""
    client = get_groq_client()
    if not client:
        return None
    try:
        completion = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
            response_format={"type": "json_object"},
        )
        raw = completion.choices[0].message.content
        return json.loads(raw)
    except Exception:
        # Fallback to alternate model if primary model fails
        try:
            alt_model = "qwen/qwen3.8-27b" if GROQ_MODEL != "qwen/qwen3.8-27b" else "openai/gpt-oss-20b"
            completion = client.chat.completions.create(
                model=alt_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.3,
                response_format={"type": "json_object"},
            )
            raw = completion.choices[0].message.content
            return json.loads(raw)
        except Exception:
            return None


def stream_explain_topic(topic_query: str, chunks: List[Dict]) -> Generator[str, None, None]:
    """Stream a grounded topic explanation from Groq or a structured local fallback."""
    context_text = "\n\n".join(
        f"[{c['document_title']} — {c['section_title']}, Page {c['page_number']}]\n{c['content']}"
        for c in chunks
    )
    client = get_groq_client()

    if client and context_text:
        try:
            stream = client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are GapFinder AI's Explain Topic tutor. Answer ONLY using the provided "
                            "study material context. Explain clearly in simple language, include an example, "
                            "and cite the document title and page number. If the context is insufficient, state that clearly."
                        ),
                    },
                    {
                        "role": "user",
                        "content": f"Topic/Question: {topic_query}\n\nRetrieved Study Context:\n{context_text}",
                    },
                ],
                temperature=0.35,
                stream=True,
            )
            for chunk in stream:
                delta = chunk.choices[0].delta.content
                if delta:
                    yield delta
            return
        except Exception:
            pass

    # Grounded fallback when GROQ_API_KEY is not configured
    if chunks:
        primary = chunks[0]
        fallback = (
            f"### {topic_query}\n\n"
            f"Based on **{primary['document_title']}** ({primary['section_title']}, Page {primary['page_number']}):\n\n"
            f"{primary['content']}\n\n"
            f"**Key Takeaway:** Focus on how these core rules apply in scenario-based problems, "
            f"and run a targeted retest once you review Page {primary['page_number']}.\n\n"
            f"*Source citation: {primary['document_title']} • Page {primary['page_number']}*"
        )
    else:
        fallback = (
            f"No uploaded study material matched **{topic_query}** yet. "
            "Upload your syllabus, notes, or textbook PDF in **My Materials** so GapFinder AI can ground explanations in your own sources."
        )
    for word in fallback.split(" "):
        yield word + " "

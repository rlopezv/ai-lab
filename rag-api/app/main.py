import os
import uuid
from typing import List, Dict, Any

import httpx
from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://ollama:11434")
QDRANT_URL = os.getenv("QDRANT_URL", "http://qdrant:6333")
COLLECTION = os.getenv("RAG_COLLECTION", "ai_lab_docs")
EMBED_MODEL = os.getenv("RAG_EMBED_MODEL", "nomic-embed-text")
CHAT_MODEL = os.getenv("RAG_CHAT_MODEL", "llama3.2:3b")
CHUNK_SIZE = int(os.getenv("RAG_CHUNK_SIZE", "900"))
CHUNK_OVERLAP = int(os.getenv("RAG_CHUNK_OVERLAP", "120"))
TOP_K = int(os.getenv("RAG_TOP_K", "5"))

app = FastAPI(title="AI Lab RAG API", version="3.0.0")
qdrant = QdrantClient(url=QDRANT_URL)


class IngestTextRequest(BaseModel):
    source: str = "manual"
    text: str
    metadata: Dict[str, Any] = {}


class QueryRequest(BaseModel):
    question: str
    top_k: int = TOP_K


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    text = text.replace("\r\n", "\n").strip()
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start = max(0, end - overlap)
    return chunks


async def embed(text: str) -> List[float]:
    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(
            f"{OLLAMA_BASE_URL}/api/embeddings",
            json={"model": EMBED_MODEL, "prompt": text},
        )
        resp.raise_for_status()
        return resp.json()["embedding"]


async def chat(prompt: str) -> str:
    async with httpx.AsyncClient(timeout=180) as client:
        resp = await client.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={
                "model": CHAT_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
            },
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"]


async def ensure_collection(vector_size: int):
    collections = qdrant.get_collections().collections
    names = {c.name for c in collections}
    if COLLECTION not in names:
        qdrant.create_collection(
            collection_name=COLLECTION,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "collection": COLLECTION,
        "embed_model": EMBED_MODEL,
        "chat_model": CHAT_MODEL,
    }


@app.post("/ingest/text")
async def ingest_text(req: IngestTextRequest):
    chunks = chunk_text(req.text)
    if not chunks:
        return {"inserted": 0, "source": req.source}

    first_vector = await embed(chunks[0])
    await ensure_collection(len(first_vector))

    points = [
        PointStruct(
            id=str(uuid.uuid4()),
            vector=first_vector,
            payload={
                "source": req.source,
                "chunk_index": 0,
                "content": chunks[0],
                "metadata": req.metadata,
            },
        )
    ]

    for idx, chunk in enumerate(chunks[1:], start=1):
        points.append(
            PointStruct(
                id=str(uuid.uuid4()),
                vector=await embed(chunk),
                payload={
                    "source": req.source,
                    "chunk_index": idx,
                    "content": chunk,
                    "metadata": req.metadata,
                },
            )
        )

    qdrant.upsert(collection_name=COLLECTION, points=points)
    return {"inserted": len(points), "source": req.source}


@app.post("/ingest/file")
async def ingest_file(file: UploadFile = File(...)):
    raw = await file.read()
    text = raw.decode("utf-8", errors="ignore")
    return await ingest_text(IngestTextRequest(source=file.filename, text=text))


@app.post("/query")
async def query(req: QueryRequest):
    question_vector = await embed(req.question)
    results = qdrant.search(
        collection_name=COLLECTION,
        query_vector=question_vector,
        limit=req.top_k,
        with_payload=True,
    )

    contexts = []
    sources = []
    for r in results:
        payload = r.payload or {}
        content = payload.get("content", "")
        source = payload.get("source", "unknown")
        chunk_index = payload.get("chunk_index", 0)
        contexts.append(f"[source={source} chunk={chunk_index} score={r.score:.4f}]\n{content}")
        sources.append({"source": source, "chunk_index": chunk_index, "score": r.score})

    prompt = f"""Responde en español usando solo el contexto recuperado.
Si el contexto no contiene la respuesta, dilo claramente.

Pregunta:
{req.question}

Contexto:
{chr(10).join(contexts)}
"""

    answer = await chat(prompt)
    return {
        "question": req.question,
        "answer": answer,
        "sources": sources,
    }

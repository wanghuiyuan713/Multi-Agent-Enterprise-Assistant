from pathlib import Path
from typing import List
from pypdf import PdfReader
from docx import Document
import chromadb
from sentence_transformers import SentenceTransformer
from app.config import settings

_client = None
_model = None

def extract_text(filename: str, payload: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        import io
        reader = PdfReader(io.BytesIO(payload))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if suffix == ".docx":
        import io
        doc = Document(io.BytesIO(payload))
        return "\n".join(p.text for p in doc.paragraphs)
    if suffix in {".txt", ".md"}:
        return payload.decode("utf-8", errors="ignore")
    raise ValueError("仅支持 PDF、DOCX、TXT、MD 文件。")

def split_text(text: str, chunk_size: int = 700, overlap: int = 100) -> List[str]:
    text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
    if not text:
        return []
    chunks, start = [], 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks

def _resources():
    global _client, _model
    if _client is None:
        _client = chromadb.PersistentClient(path=str(settings.chroma_path))
    if _model is None:
        _model = SentenceTransformer(settings.embedding_model)
    return _client, _model

def add_document(filename: str, payload: bytes) -> int:
    text = extract_text(filename, payload)
    chunks = split_text(text)
    if not chunks:
        raise ValueError("文件中没有提取到可用文本。")
    client, model = _resources()
    collection = client.get_or_create_collection("enterprise_knowledge")
    embeddings = model.encode(chunks, normalize_embeddings=True).tolist()
    ids = [f"{filename}-{i}" for i in range(len(chunks))]
    collection.upsert(
        ids=ids, documents=chunks, embeddings=embeddings,
        metadatas=[{"source": filename, "chunk": i} for i in range(len(chunks))]
    )
    return len(chunks)

def search_knowledge(query: str, top_k: int = 4):
    client, model = _resources()
    collection = client.get_or_create_collection("enterprise_knowledge")
    if collection.count() == 0:
        return []
    vector = model.encode([query], normalize_embeddings=True).tolist()
    result = collection.query(query_embeddings=vector, n_results=min(top_k, collection.count()))
    rows = []
    for doc, meta, distance in zip(
        result["documents"][0], result["metadatas"][0], result["distances"][0]
    ):
        rows.append({"text": doc, "source": meta.get("source", "未知文件"),
                     "distance": float(distance)})
    return rows

import hashlib
import os

os.environ["CHROMA_TELEMETRY_ENABLED"] = "false"
os.environ["CHROMA_SKIP_UPDATE_CHECK"] = "true"
os.environ["ANONYMIZED_TELEMETRY"] = "false"

from src.config import CHROMA_DB_DIR, TOP_K_RETRIEVAL


_embed_model = None
_client = None
_collection = None


def _get_embedding_model():
    global _embed_model
    if _embed_model is None:
        from sentence_transformers import SentenceTransformer
        _embed_model = SentenceTransformer(
            "all-MiniLM-L6-v2", local_files_only=True
        )
    return _embed_model


def _get_collection():
    global _client, _collection
    if _collection is None:
        import chromadb
        _client = chromadb.PersistentClient(
            path=str(CHROMA_DB_DIR)
        )
        _collection = _client.get_or_create_collection(
            name="knowledge_base",
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


def add_chunks(chunks: list[str]) -> None:
    collection = _get_collection()
    model = _get_embedding_model()
    embeddings = model.encode(chunks).tolist()
    ids = [hashlib.md5(c.encode()).hexdigest() for c in chunks]

    existing = collection.get(ids=ids)
    new_ids = [id_ for id_ in ids if id_ not in existing.get("ids", [])]
    new_chunks = [c for c, id_ in zip(chunks, ids) if id_ in new_ids]
    new_embeddings = [e for e, id_ in zip(embeddings, ids) if id_ in new_ids]

    if new_chunks:
        collection.add(
            embeddings=new_embeddings,
            documents=new_chunks,
            ids=new_ids,
        )
        print(f"📚 Added {len(new_chunks)} chunks to knowledge base", flush=True)


def search(query: str) -> list[str]:
    collection = _get_collection()
    model = _get_embedding_model()
    query_embedding = model.encode([query]).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(TOP_K_RETRIEVAL, collection.count()),
    )

    return results["documents"][0] if results["documents"] else []

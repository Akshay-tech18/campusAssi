from pathlib import Path

from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import KNOWLEDGE_BASE_DIR, CHUNK_SIZE, CHUNK_OVERLAP
from src.rag_engine import add_chunks


def load_knowledge_base() -> None:
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )

    all_chunks = []

    for filepath in KNOWLEDGE_BASE_DIR.rglob("*"):
        if filepath.suffix.lower() == ".pdf":
            chunks = _load_pdf(filepath, text_splitter)
        elif filepath.suffix.lower() in {".txt", ".md"}:
            chunks = _load_text(filepath, text_splitter)
        else:
            continue
        all_chunks.extend(chunks)
        print(f"  ✓ {filepath.name} ({len(chunks)} chunks)")

    if all_chunks:
        add_chunks(all_chunks)
        print(f"\n✅ Total: {len(all_chunks)} chunks indexed", flush=True)
    else:
        print("⚠️  No documents found in knowledge_base/", flush=True)


def _load_pdf(path: Path, splitter) -> list[str]:
    reader = PdfReader(str(path))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    return splitter.split_text(text)


def _load_text(path: Path, splitter) -> list[str]:
    text = path.read_text(encoding="utf-8")
    return splitter.split_text(text)

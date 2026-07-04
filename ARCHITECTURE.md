# Architecture & Workflow

## Overview

**Campus Assistant** is a local, voice-to-voice RAG (Retrieval-Augmented Generation) system built for the JAMES campus robot project at New Horizon College of Engineering. It allows a user to speak a question and receive a spoken answer, with facts retrieved from a local knowledge base.

All processing runs locally except for `edge-tts` (which uses Microsoft's Edge TTS web service) and optional model downloads on first run.

---

## End-to-End Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                     main.py (loop)                          │
│                                                             │
│   ┌──────────┐    ┌──────┐    ┌───────────┐    ┌───────┐   │
│   │ VAD      │───→│ STT  │───→│ RAG       │───→│ LLM   │   │
│   │(listen)  │    │(whis-│    │(chromadb) │    │(ollama│   │
│   │          │    │ per) │    │           │    │)      │   │
│   └──────────┘    └──────┘    └───────────┘    └───────┘   │
│                                                       │     │
│                                                       ↓     │
│                                                   ┌───────┐ │
│                                                   │ TTS   │ │
│                                                   │(speak)│ │
│                                                   └───────┘ │
└─────────────────────────────────────────────────────────────┘
```

### Step-by-step

| Step | File | What happens |
|---|---|---|
| **0. Startup** | `document_loader.py` | All files in `knowledge_base/` are read, split into 512-char overlapping chunks, embedded with `all-MiniLM-L6-v2`, and stored in ChromaDB (deduplicated by MD5 hash). |
| **1. Listen** | `vad.py` | Opens the microphone (16 kHz, mono). Silero VAD processes 512-sample chunks and detects speech start/end. Audio is buffered until 1.5 seconds of silence, then returned as a numpy array. |
| **2. Transcribe** | `stt.py` | The audio buffer is fed to `faster-whisper` (base model, CPU, INT8). Returns the transcribed text. |
| **3. Retrieve** | `rag_engine.py` | The query text is embedded with the same `all-MiniLM-L6-v2` model. ChromaDB is queried with cosine similarity for the top-3 most relevant chunks. Returns the chunk texts. |
| **4. Generate** | `llm.py` | A prompt is built: system instruction + retrieved context + user question. Sent to Ollama (`llama3.2`) via HTTP POST (`/api/generate`). Returns the generated answer. |
| **5. Speak** | `tts.py` | The answer is sent to `edge-tts` (Microsoft Edge TTS, voice: `en-US-JennyNeural`). The resulting MP3 is saved to a temp file, played with `afplay`, then deleted. Falls back to macOS `say` on error. |

Steps 1–5 repeat in a loop until Ctrl+C.

---

## System Architecture

### Project Structure

```
campusAssi/
├── main.py                  # Entry point — orchestration loop
├── requirements.txt         # Python dependencies
├── SETUP.md                 # Setup instructions (this file)
├── ARCHITECTURE.md          # Architecture docs (this file)
├── .gitignore
├── src/
│   ├── __init__.py          # Package marker
│   ├── config.py            # Central configuration & constants
│   ├── vad.py               # Voice Activity Detection (Silero VAD)
│   ├── stt.py               # Speech-to-Text (faster-whisper)
│   ├── rag_engine.py        # RAG: ChromaDB vector store + embeddings
│   ├── llm.py               # LLM interface (Ollama)
│   ├── tts.py               # Text-to-Speech (edge-tts)
│   └── document_loader.py   # Document ingestion & chunking
├── knowledge_base/
│   └── RAG Knowledge Base.txt   # Default campus knowledge corpus
└── chroma_db/               # Persistent vector store (auto-generated)
```

### Component Diagram

```
┌───────────┐     ┌──────────────┐     ┌──────────────────┐
│  User     │────→│  Microphone   │────→│  Silero VAD      │
│ (speaks)  │     │ (sounddevice) │     │  (PyTorch)       │
└───────────┘     └──────────────┘     └────────┬─────────┘
                                                │ audio array
                                                ↓
┌───────────┐     ┌──────────────────┐     ┌──────────────┐
│ Speaker   │←────│  edge-tts / say  │←────│ faster-whisper│
│ (hears)   │     │  (TTS)           │     │ (STT)        │
└───────────┘     └──────────────────┘     └──────────────┘
                                                   │ text
                                                   ↓
┌───────────┐     ┌──────────────────┐     ┌──────────────┐
│  Ollama   │←────│  Prompt Builder  │←────│  ChromaDB    │
│ (llama3.2)│     │  (llm.py)        │     │  + Embedding │
└───────────┘     └──────────────────┘     └──────────────┘
```

### Data Flow

1. **Audio** (16 kHz float32) → `vad.py` → numpy array
2. **Numpy array** → `stt.py` → string (query text)
3. **String** → `rag_engine.py` → `List[str]` (relevant context chunks)
4. **String + List[str]** → `llm.py` → `POST /api/generate` → string (answer)
5. **String** → `tts.py` → MP3 file → `afplay` → sound waves

---

## Key Design Decisions

- **Local-first**: No cloud dependency (except edge-tts). Ollama runs the LLM locally, ChromaDB is file-based, and Whisper runs on CPU.
- **Lazy loading**: Heavy models (Whisper, embedding model, VAD) are loaded on first use and cached globally via module-level `_model` variables. Startup is fast even on modest hardware.
- **Deduplication**: Document chunks are MD5-hashed. Only new (not-yet-indexed) chunks are added to ChromaDB, making restarts safe.
- **Graceful fallbacks**: edge-tts failure → macOS `say`; empty retrieval → "no relevant context" in prompt; short/broken audio → loop continues silently.
- **Configurable**: All tunables (model names, sizes, URLs, chunk params) live in `config.py` and can be overridden via environment variables.

---

## Dependencies

| Package | Version | Purpose |
|---|---|---|
| `silero-vad` | 6.2.1 | Voice Activity Detection |
| `faster-whisper` | 1.1.1 | Speech-to-Text |
| `sentence-transformers` | 3.4.1 | Text embeddings |
| `chromadb` | 1.0.0 | Vector database |
| `edge-tts` | 7.1.0 | Text-to-Speech (Microsoft Edge) |
| `pypdf` | 5.4.0 | PDF text extraction |
| `langchain-text-splitters` | 0.3.8 | Document chunking |
| `sounddevice` | 0.5.1 | Microphone input |
| `numpy` | 2.2.4 | Array operations |
| `requests` | 2.32.3 | HTTP calls to Ollama |

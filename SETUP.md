# Setup & System Requirements

## System Requirements

| Requirement | Minimum | Recommended |
|---|---|---|
| **OS** | macOS 12+ / Linux / Windows | macOS 14+ |
| **CPU** | 4 cores | 8 cores |
| **RAM** | 8 GB | 16 GB |
| **Storage** | 5 GB free | 10 GB free |
| **Microphone** | Built-in or external | Noise-cancelling |
| **Internet** | Required (first run only for model downloads, plus edge-tts) | Broadband |
| **Python** | 3.10+ | 3.11+ |

### Optional (for the LLM layer)

- [Ollama](https://ollama.com/) installed locally (default model: `llama3.2`, ~2 GB)
- Or any Ollama-compatible model — configured via `OLLAMA_MODEL` env var

---

## Installation

### 1. Clone the repository

```bash
git clone <repo-url>
cd campusAssi
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate   # macOS / Linux
# .venv\Scripts\activate    # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ollama (if not already installed)

```bash
# macOS
brew install ollama

# Linux
curl -fsSL https://ollama.com/install.sh | sh
```

Then pull the default model:

```bash
ollama pull llama3.2
```

For embeddings, pull the embedding model:

```bash
ollama pull nomic-embed-text
```

---

## How to Run

Make sure Ollama is running in the background, then:

```bash
python main.py
```

You will see:

```
==================================================
  🎙️  Campus Assistant — Voice-to-Voice RAG
==================================================

📥 Loading knowledge base (may take a few seconds)...

🔊 Speak your question. Press Ctrl+C to quit.
```

Speak into your microphone after the prompt. The assistant will transcribe, retrieve context, generate an answer, and speak it back.

Press **Ctrl+C** to exit.

---

## Configuration via Environment Variables

| Variable | Default | Description |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama API endpoint |
| `OLLAMA_MODEL` | `llama3.2` | LLM model for answer generation |
| `OLLAMA_EMBED_MODEL` | `nomic-embed-text` | Embedding model (used by Ollama) |
| `WHISPER_MODEL_SIZE` | `base` | Whisper model size (`tiny`, `base`, `small`, `medium`, `large`) |

Example:

```bash
OLLAMA_MODEL="llama3.2:latest" python main.py
```

---

## Adding Knowledge

Place `.txt`, `.md`, or `.pdf` files inside `knowledge_base/`. The system will automatically detect, chunk, and index them into ChromaDB on startup.

```
knowledge_base/
├── your-document.txt
├── campus-map.pdf
└── faq.md
```

#!/usr/bin/env python3
import signal
import sys

from src.vad import listen_for_speech
from src.stt import transcribe
from src.rag_engine import search
from src.llm import ask
from src.tts import say
from src.document_loader import load_knowledge_base


def main():
    print("=" * 50, flush=True)
    print("  🎙️  Campus Assistant — Voice-to-Voice RAG", flush=True)
    print("=" * 50, flush=True)

    print("\n📥 Loading knowledge base (may take a few seconds)...", flush=True)
    load_knowledge_base()

    print("\n🔊 Speak your question. Press Ctrl+C to quit.\n", flush=True)

    def handle_exit(*_):
        print("\n\n👋 Goodbye!", flush=True)
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_exit)

    while True:
        audio = listen_for_speech()
        if audio is None:
            continue

        print("📝 Transcribing...", flush=True)
        query = transcribe(audio)
        if not query:
            continue
        print(f"   You said: {query}", flush=True)

        print("🔍 Searching knowledge base...", flush=True)
        context = search(query)
        print(f"   Found {len(context)} relevant passages", flush=True)

        print("🤖 Generating answer...", flush=True)
        answer = ask(query, context)
        print(f"   Answer: {answer}", flush=True)

        print("🔊 Speaking...", flush=True)
        say(answer)
        print(flush=True)


if __name__ == "__main__":
    main()

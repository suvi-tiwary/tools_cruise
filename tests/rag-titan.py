"""Real RAG pipeline using rag-titan + stream-cruise (event stream & async stream)."""

import asyncio
import logging

from rag_titan import SimpleRAG, setup_logging
from rag_titan.chunking import WordChunker
from rag_titan.generation import BaseGenerator
from rag_titan.retrieval import BM25Retriever
from rag_titan.retrieval.rerankers import NoReranker
from rag_titan.vector_stores import MemoryStore

from stream_cruise import disable_streaming, enable_streaming, stream_text


class LocalEchoGenerator(BaseGenerator):
    """Simple offline generator so rag-titan runs without needing an Ollama server."""

    def generate(self, query, chunks):
        best = chunks[0]
        return f"{best['text']} (source: {best['source']})"


def build_rag() -> SimpleRAG:
    """Create a real SimpleRAG instance from rag-titan with an in-memory store."""
    chunker = WordChunker(chunk_size=30, overlap=5)
    store = MemoryStore()

    docs = {
        "policy.txt": "Employees get 20 paid leave days per year plus public holidays.",
        "setup.txt": "Install stream-cruise with: pip install stream-cruise.",
    }
    chunks = [
        {"id": f"{name}:{idx}", "text": piece, "source": name}
        for name, text in docs.items()
        for idx, piece in enumerate(chunker.split_text(text))
    ]
    store.add(chunks, vectors=[[0.0]] * len(chunks))

    retriever = BM25Retriever(store)
    return SimpleRAG(retriever, NoReranker(), LocalEchoGenerator(None, ""), top_k=2, top_n=1)


def rag_event_stream(rag: SimpleRAG, question: str):
    """Sync event stream yielding rag-titan steps and answer words."""
    yield {"message": f"[bold cyan]Question:[/bold cyan] {question}\n"}
    yield {"message": "[bold yellow]Running rag-titan SimpleRAG...[/bold yellow]\n"}
    answer = rag.run(question)["answer"]
    yield {"message": "[bold green]Answer:[/bold green] "}
    for word in answer.split():
        yield f"{word} "


async def async_rag_stream(rag: SimpleRAG, question: str):
    """Async stream yielding rag-titan answer tokens non-blockingly."""
    yield f"[bold magenta][Async rag-titan][/bold magenta] {question}\n"
    await asyncio.sleep(0.03)
    answer = rag.run(question)["answer"]
    yield "[bold green]Answer:[/bold green] "
    for word in answer.split():
        await asyncio.sleep(0.02)
        yield f"{word} "


async def run_async_demo(rag: SimpleRAG):
    # background=True captures rag-titan's own logs + print() without blocking asyncio
    enable_streaming(delay=0.015, background=True)
    setup_logging("INFO")
    logging.info("rag-titan SimpleRAG ready")
    disable_streaming()

    await stream_text(async_rag_stream(rag, "How to install stream-cruise?"), delay=0.015)


def main():
    rag = build_rag()

    # 1. Sync event stream from rag-titan
    stream_text(rag_event_stream(rag, "How many leave days do I get?"), delay=0.015)

    # 2. Async logs + async stream from rag-titan
    asyncio.run(run_async_demo(rag))


if __name__ == "__main__":
    main()

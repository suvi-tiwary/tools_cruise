"""Simple RAG example testing sync event streams and async streams with stream-cruise."""

import asyncio
import logging

from stream_cruise import disable_streaming, enable_streaming, stream_text

DOCS = {
    "policy.txt": "Employees get 20 paid leave days per year plus public holidays.",
    "setup.txt": "Install stream-cruise with: pip install stream-cruise.",
}


def find_best_doc(question: str) -> tuple[str, str]:
    """Find the most relevant document by simple word overlap."""
    words = set(question.lower().split())
    best_name, best_text, best_score = "", "", -1
    for name, text in DOCS.items():
        score = len(words & set(text.lower().split()))
        if score > best_score:
            best_name, best_text, best_score = name, text, score
    return best_name, best_text


def rag_event_stream(question: str):
    """Sync event stream simulating a simple RAG pipeline (like rag-titan)."""
    yield {"message": f"[bold cyan]Question:[/bold cyan] {question}\n"}
    yield {"message": "[bold yellow]1. Searching documents...[/bold yellow]\n"}
    source, chunk = find_best_doc(question)
    yield {"message": f"[bold green]2. Found in {source}:[/bold green] "}
    for word in chunk.split():
        yield f"{word} "


async def async_rag_stream(question: str):
    """Async event stream simulating an async RAG answer."""
    yield f"[bold magenta][Async RAG][/bold magenta] {question}\n"
    await asyncio.sleep(0.03)
    source, chunk = find_best_doc(question)
    yield f"[bold green]Source ({source}):[/bold green] "
    for word in chunk.split():
        await asyncio.sleep(0.02)
        yield f"{word} "


async def run_async_demo():
    # background=True lets print() and logging stream without blocking asyncio
    enable_streaming(delay=0.015, background=True)
    print("Starting async RAG test...")
    logging.info("RAG index ready (2 docs)")
    disable_streaming()

    await stream_text(async_rag_stream("How to install stream-cruise?"), delay=0.015)


def main():
    # 1. Sync event stream
    stream_text(rag_event_stream("How many leave days do I get?"), delay=0.015)

    # 2. Async logs + async stream
    asyncio.run(run_async_demo())


if __name__ == "__main__":
    main()

"""Compare retrieval score separation for chunk sizes 80, 140 and 250 words.

Run from the repository root:
    python -m scripts.calibrate path/to/Sound.pdf

This prints measured scores from the local PDF and local Ollama embedding model.
Use the suggested midpoint only when min(in-scope) is greater than max(out-of-scope).
"""
import sys
import numpy as np

from app.extract import extract_text
from app.chunker import chunk_text
from app.llm import get_embedding

IN_SCOPE = [
    "How is sound produced?",
    "What is frequency?",
    "Why can't sound travel in vacuum?",
    "What is an echo?",
    "What are ultrasound uses?",
]
OUT_OF_SCOPE = [
    "Who won the cricket world cup?",
    "How do I bake a cake?",
    "What is the capital of France?",
    "Explain photosynthesis.",
    "Write a Python loop.",
]


def score_question(question, chunks, vectors):
    query = get_embedding("search_query: " + question)
    return float(np.max(vectors @ query))


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m scripts.calibrate path/to/Sound.pdf")

    pages = extract_text(sys.argv[1])
    if not pages:
        raise SystemExit("No extractable text found in PDF.")

    for size in (80, 140, 250):
        overlap = min(30, size // 4)
        chunks = chunk_text(pages, chunk_size=size, overlap=overlap)
        vectors = np.vstack([
            get_embedding("search_document: " + chunk["text"])
            for chunk in chunks
        ])
        inside = [score_question(q, chunks, vectors) for q in IN_SCOPE]
        outside = [score_question(q, chunks, vectors) for q in OUT_OF_SCOPE]
        min_inside = min(inside)
        max_outside = max(outside)
        print(f"\nchunk_size={size}, overlap={overlap}, chunks={len(chunks)}")
        print("in-scope :", [round(value, 3) for value in inside])
        print("out-scope:", [round(value, 3) for value in outside])
        if min_inside > max_outside:
            print("suggested MIN_SIM:", round((min_inside + max_outside) / 2, 3))
        else:
            print("NO CLEAN THRESHOLD: improve extraction/chunking before tuning MIN_SIM.")


if __name__ == "__main__":
    main()

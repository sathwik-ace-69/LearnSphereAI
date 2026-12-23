"""Compare retrieval separation for 80, 140 and 250-word chunks.

Run: python -m scripts.calibrate path/to/Sound.pdf
Uses batched Ollama embeddings (16 texts per request).
"""
import sys
import numpy as np

from app.extract import extract_text
from app.chunker import chunk_text
from app.llm import get_embeddings, get_embedding

IN_SCOPE = [
    "How is sound produced?", "What is frequency?",
    "Why can't sound travel in vacuum?", "What is an echo?",
    "What are ultrasound uses?",
]
OUT_OF_SCOPE = [
    "Who won the cricket world cup?", "How do I bake a cake?",
    "What is the capital of France?", "Explain photosynthesis.",
    "Write a Python loop.",
]


def batched_embeddings(texts, batch_size=16):
    batches = [
        get_embeddings(texts[i:i + batch_size])
        for i in range(0, len(texts), batch_size)
    ]
    return np.vstack(batches)


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m scripts.calibrate path/to/Sound.pdf")
    pages = extract_text(sys.argv[1])
    if not pages:
        raise SystemExit("No extractable text found in PDF.")

    for size in (80, 140, 250):
        overlap = min(30, size // 4)
        chunks = chunk_text(pages, chunk_size=size, overlap=overlap)
        vectors = batched_embeddings([
            "search_document: " + chunk["text"] for chunk in chunks
        ])
        inside = [
            float(np.max(vectors @ get_embedding("search_query: " + q)))
            for q in IN_SCOPE
        ]
        outside = [
            float(np.max(vectors @ get_embedding("search_query: " + q)))
            for q in OUT_OF_SCOPE
        ]
        min_inside, max_outside = min(inside), max(outside)
        print(f"\nchunk_size={size}, overlap={overlap}, chunks={len(chunks)}")
        print("in-scope :", [round(v, 3) for v in inside])
        print("out-scope:", [round(v, 3) for v in outside])
        if min_inside > max_outside:
            print("suggested MIN_SIM:", round((min_inside + max_outside) / 2, 3))
        else:
            print("NO CLEAN THRESHOLD: improve extraction/chunking before tuning MIN_SIM.")


if __name__ == "__main__":
    main()

"""Extract a PDF and inspect the chunks produced by LearnSphere AI.

Run: python -m scripts.show_chunks path/to/Sound.pdf
"""
import sys

from app.extract import extract_text
from app.chunker import chunk_text


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m scripts.show_chunks path/to/file.pdf")

    pages = extract_text(sys.argv[1])
    chunks = chunk_text(pages)

    with open("chunks.txt", "w", encoding="utf-8") as output:
        for number, chunk in enumerate(chunks, start=1):
            output.write(
                f"--- Chunk {number} | page {chunk['page']} ---\n"
                f"{chunk['text']}\n\n"
            )

    print(f"Extracted {len(pages)} pages into {len(chunks)} chunks.")
    print("Saved chunk preview to chunks.txt")


if __name__ == "__main__":
    main()

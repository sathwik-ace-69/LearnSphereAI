"""Quickly inspect image retrieval for a set of chapter questions.

Run: python -m scripts.try_images <topic_id>
"""
import sys

from app.rag import answer_question
from app.images import retrieve_images


QUESTIONS = [
    "How is sound produced by a school bell?",
    "How do we produce voice?",
    "What is an echo?",
    "What are compression and rarefaction?",
    "What happens when a rubber band is plucked?",
    "Which parts of musical instruments vibrate?",
]


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m scripts.try_images <topic_id>")

    topic_id = sys.argv[1]
    for question in QUESTIONS:
        result = answer_question(topic_id, question)
        images = retrieve_images(
            topic_id, question, result["answer"],
            grounded=result.get("grounded", False)
        )
        match = (
            f"{images[0]['filename']} (score {images[0]['similarity']})"
            if images else "no image"
        )
        print(f"{question}\n  -> {match}")


if __name__ == "__main__":
    main()

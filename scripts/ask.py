"""Ask questions against an already indexed topic.

Run the API once to create an index by uploading a PDF, then:
python -m scripts.ask <topic_id>
"""
import sys

from app.rag import answer_question


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m scripts.ask <topic_id>")

    topic_id = sys.argv[1]
    print("LearnSphere AI interactive terminal. Press Enter on a blank line to exit.")

    while True:
        question = input("\nQuestion: ").strip()
        if not question:
            break

        result = answer_question(topic_id, question)
        print(f"\nAnswer: {result['answer']}")
        print(f"Grounded: {result['grounded']} | Retrieval score: {result['top_score']:.3f}")
        if result["sources"]:
            print("Source pages:", ", ".join(map(str, result["sources"])))


if __name__ == "__main__":
    main()

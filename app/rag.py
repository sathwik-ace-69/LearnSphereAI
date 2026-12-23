
import numpy as np

from app.llm import get_embedding, generate_answer
from app.store import load_index
from app.config import TOP_K, MIN_SIMILARITY


def answer_question(topic_id, question):
    chunks, vectors = load_index(topic_id)

    if chunks is None:
        return {
            "answer": "Please upload a study PDF first.",
            "sources": []
        }

    question_vector = get_embedding(question)

    similarities = np.dot(vectors, question_vector)

    best_indices = np.argsort(similarities)[::-1][:TOP_K]

    relevant_chunks = []

    for index in best_indices:
        if similarities[index] >= MIN_SIMILARITY:
            relevant_chunks.append(chunks[index])

    if not relevant_chunks:
        return {
            "answer": "I couldn't find this information in your uploaded study material.",
            "sources": []
        }

    context = "\n\n".join(
        chunk["text"] for chunk in relevant_chunks
    )

    answer = generate_answer(question, context)

    sources = list(set(
        chunk["page"] for chunk in relevant_chunks
    ))

    return {
        "answer": answer,
        "sources": sorted(sources)
    }

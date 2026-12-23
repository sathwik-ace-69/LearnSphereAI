import numpy as np

from app.llm import get_embedding, generate_answer
from app.store import load_index
from app.config import TOP_K, MIN_SIMILARITY

REFUSAL_TEXT = "I couldn't find this information in your uploaded study material."


def answer_question(topic_id, question):
    chunks, vectors = load_index(topic_id)

    if chunks is None:
        return {
            "answer": "Please upload a study PDF first.",
            "sources": [],
            "grounded": False,
            "top_score": 0.0
        }

    question_vector = get_embedding("search_query: " + question)
    similarities = np.dot(vectors, question_vector)
    best_indices = np.argsort(similarities)[::-1][:TOP_K]
    top_score = float(similarities[best_indices[0]]) if len(best_indices) else 0.0

    relevant_chunks = [
        chunks[index]
        for index in best_indices
        if similarities[index] >= MIN_SIMILARITY
    ]

    if not relevant_chunks:
        return {
            "answer": REFUSAL_TEXT,
            "sources": [],
            "grounded": False,
            "top_score": top_score
        }

    context = "\n\n".join(chunk["text"] for chunk in relevant_chunks)
    answer = generate_answer(question, context)
    refused = REFUSAL_TEXT.lower() in answer.lower()

    sources = [] if refused else sorted({
        chunk["page"] for chunk in relevant_chunks
    })

    return {
        "answer": answer,
        "sources": sources,
        "grounded": not refused,
        "top_score": top_score
    }

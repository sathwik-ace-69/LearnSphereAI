import os
import json
import numpy as np

from app.config import DATA_DIR
from app.llm import get_embedding


IMAGE_SIMILARITY_THRESHOLD = 0.45
REFUSAL_TEXT = "I couldn't find this information in your uploaded study material."


def retrieve_images(topic_id, question, answer="", grounded=True):
    """Return at most one relevant image using question/answer semantic similarity."""
    if not grounded or REFUSAL_TEXT.lower() in answer.lower():
        return []

    topic_dir = os.path.join(DATA_DIR, "images", topic_id)
    catalog_dir = topic_dir
    catalog_path = os.path.join(catalog_dir, "images.json")

    # A chapter-wide image catalog may be stored separately from a particular
    # upload's generated topic ID. Use the first available catalog as fallback.
    if not os.path.exists(catalog_path):
        image_root = os.path.join(DATA_DIR, "images")
        candidates = [
            os.path.join(image_root, name)
            for name in sorted(os.listdir(image_root))
            if os.path.isfile(os.path.join(image_root, name, "images.json"))
        ] if os.path.isdir(image_root) else []
        if not candidates:
            return []
        catalog_dir = candidates[0]
        catalog_path = os.path.join(catalog_dir, "images.json")

    try:
        with open(catalog_path, "r", encoding="utf-8") as file:
            images = json.load(file)

        if not isinstance(images, list) or not images:
            return []

        query_vector = get_embedding("search_query: " + question.strip())
        answer_vector = get_embedding("search_query: " + answer[:500])

        best_image = None
        best_score = -1.0

        for item in images:
            required_fields = ["title", "description", "keywords", "filename"]
            if not all(field in item for field in required_fields):
                continue
            if not isinstance(item["keywords"], list):
                continue

            description = (
                f"search_document: {item['title']}. "
                f"{', '.join(item['keywords'])}. {item['description']}"
            )
            image_vector = get_embedding(description)

            question_similarity = float(np.dot(query_vector, image_vector))
            answer_similarity = float(np.dot(answer_vector, image_vector))
            score = 0.6 * question_similarity + 0.4 * answer_similarity

            combined_text = (question + " " + answer[:500]).lower()
            keyword_matches = sum(
                1 for keyword in item["keywords"]
                if keyword.lower() in combined_text
            )
            score += min(0.03 * keyword_matches, 0.06)

            if score > best_score:
                best_score = score
                best_image = {
                    "title": item["title"],
                    "filename": item["filename"],
                    "similarity": round(score, 3),
                    "url": "/data/images/" + os.path.basename(catalog_dir) + "/" + item["filename"]
                }

        if best_image is None or best_score < IMAGE_SIMILARITY_THRESHOLD:
            return []

        return [best_image]

    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError):
        return []

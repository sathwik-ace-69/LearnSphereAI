
import os
import json
import numpy as np

from app.config import DATA_DIR
from app.llm import get_embedding


IMAGE_SIMILARITY_THRESHOLD = 0.45


def retrieve_images(topic_id, question, answer=""):

    catalog_path = os.path.join(
        DATA_DIR,
        "images",
        topic_id,
        "images.json"
    )

    if not os.path.exists(catalog_path):
        return []

    try:
        with open(catalog_path, "r", encoding="utf-8") as file:
            images = json.load(file)

        if not isinstance(images, list) or not images:
            return []

        search_text = question.strip()

        query_vector = get_embedding(search_text)

        best_image = None
        best_similarity = -1

        for item in images:

            required_fields = ["title", "description", "keywords", "filename"]

            if not all(field in item for field in required_fields):
                continue

            if not isinstance(item["keywords"], list):
                continue

            description = (
                f"{item['title']} "
                f"{item['description']} "
                f"{' '.join(item['keywords'])}"
            )

            image_vector = get_embedding(description)

            similarity = float(
                np.dot(query_vector, image_vector)
            )

            if similarity > best_similarity:
                best_similarity = similarity

                best_image = {
                    "title": item["title"],
                    "filename": item["filename"],
                    "similarity": similarity
                }

        if best_image is None:
            return []

        if best_similarity < IMAGE_SIMILARITY_THRESHOLD:
            return []

        return [best_image]

    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError):
        return []


import os
import json
import numpy as np

from app.config import INDEX_DIR


def save_index(topic_id, chunks, embeddings):
    topic_dir = os.path.join(INDEX_DIR, topic_id)
    os.makedirs(topic_dir, exist_ok=True)

    vectors = np.array(embeddings, dtype=np.float32)

    np.save(
        os.path.join(topic_dir, "vectors.npy"),
        vectors
    )

    with open(
        os.path.join(topic_dir, "chunks.json"),
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(chunks, file, ensure_ascii=False, indent=2)


def load_index(topic_id):
    topic_dir = os.path.join(INDEX_DIR, topic_id)

    vectors_path = os.path.join(topic_dir, "vectors.npy")
    chunks_path = os.path.join(topic_dir, "chunks.json")

    if not os.path.exists(vectors_path) or not os.path.exists(chunks_path):
        return None, None

    vectors = np.load(vectors_path)

    with open(chunks_path, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    return chunks, vectors

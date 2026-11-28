"""Find example passages that are semantically similar to a prompt."""

import logging
from pathlib import Path

import numpy as np

MODEL_PATH = Path.home() / "models" / "all-MiniLM-L6-v2"
PASSAGES = [
    "An embedding model converts text into a list of numbers that represents aspects of its meaning.",
    "Semantic search finds passages by comparing vector embeddings instead of relying only on exact word matches.",
    "Cosine similarity compares vector directions; a score closer to one means the vectors point in similar directions.",
    "Retrieval-augmented generation retrieves relevant text and gives it to a language model to help answer a question.",
    "Python virtual environments isolate a project's dependencies so packages in one project do not interfere with another.",
    "Vector databases store embeddings and retrieve items whose vectors are similar to a search query.",
]

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def cosine_similarity(first, second):
    first = np.asarray(first, dtype=float)
    second = np.asarray(second, dtype=float)

    if first.shape != second.shape:
        raise ValueError("Vectors must have the same number of dimensions.")
    if first.size == 0:
        raise ValueError("Vectors must not be empty.")

    magnitude_first = np.linalg.norm(first)
    magnitude_second = np.linalg.norm(second)
    if magnitude_first == 0 or magnitude_second == 0:
        raise ValueError("Cosine similarity is undefined for zero vectors.")

    return float(np.dot(first, second) / (magnitude_first * magnitude_second))


def rank_passages(query_vector, passage_vectors, passages, top_k=3):
    if len(passage_vectors) != len(passages):
        raise ValueError("There must be one vector for each passage.")
    if top_k < 1:
        raise ValueError("top_k must be at least one.")

    ranked = [
        (cosine_similarity(query_vector, passage_vector), passage)
        for passage_vector, passage in zip(passage_vectors, passages)
    ]
    ranked.sort(key=lambda result: result[0], reverse=True)
    return ranked[:top_k]


def main():
    query = input("What would you like to search for? ").strip()
    if not query:
        raise SystemExit("Please enter a non-empty prompt.")

    from sentence_transformers import SentenceTransformer

    logger.info("Loading local embedding model from: %s", MODEL_PATH)
    model = SentenceTransformer(str(MODEL_PATH), local_files_only=True)

    passage_vectors = model.encode(
        PASSAGES,
        convert_to_numpy=True,
        show_progress_bar=False,
    )
    query_vector = model.encode(
        query,
        convert_to_numpy=True,
        show_progress_bar=False,
    )

    print("\nClosest passages:")
    for rank, (score, passage) in enumerate(
        rank_passages(query_vector, passage_vectors, PASSAGES),
        start=1,
    ):
        print(f"{rank}. ({score:.3f}) {passage}")


if __name__ == "__main__":
    main()

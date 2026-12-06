from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

from app.core.config import settings


class EmbeddingServiceError(RuntimeError):
    pass


@lru_cache(maxsize=1)
def get_embedding_model():
    try:
        return SentenceTransformer(
            settings.EMBEDDING_MODEL,
            device=settings.MODEL_DEVICE,
            local_files_only=True,
        )

    except Exception as exc:
        raise EmbeddingServiceError(
            "Embedding model is unavailable. "
            "Please complete the model setup."
        ) from exc


def encode_texts(texts: list[str]) -> np.ndarray:
    if not texts:
        return np.empty(
            (0, 384),
            dtype=np.float32,
        )

    cleaned = [
        " ".join(text.split())[:12000]
        for text in texts
    ]

    model = get_embedding_model()

    try:
        embeddings = model.encode(
            cleaned,
            batch_size=16,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )

        return np.asarray(
            embeddings,
            dtype=np.float32,
        )

    except Exception as exc:
        raise EmbeddingServiceError(
            "Unable to generate semantic embeddings."
        ) from exc


@lru_cache(maxsize=512)
def encode_single_text(text: str) -> tuple:
    embedding = encode_texts([text])[0]

    return tuple(
        float(value)
        for value in embedding
    )


def cosine_similarity(
    first,
    second,
) -> float:

    first = np.asarray(
        first,
        dtype=np.float32,
    )

    second = np.asarray(
        second,
        dtype=np.float32,
    )

    denominator = (
        np.linalg.norm(first)
        * np.linalg.norm(second)
    )

    if denominator == 0:
        return 0.0

    similarity = float(
        np.dot(first, second) / denominator
    )

    return float(
        np.clip(similarity, -1.0, 1.0)
    )


def semantic_similarity(
    first_text: str,
    second_text: str,
) -> float:

    if not first_text.strip():
        return 0.0

    if not second_text.strip():
        return 0.0

    first = encode_single_text(first_text)
    second = encode_single_text(second_text)

    return max(
        0.0,
        cosine_similarity(first, second),
    )
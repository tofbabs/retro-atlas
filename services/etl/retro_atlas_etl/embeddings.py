"""Optional embedding pipeline — off by default.

Enable with ETL_EMBEDDINGS_ENABLED=true and install the 'embeddings' extra:
    uv pip install -e '.[embeddings]'
"""
from __future__ import annotations

from typing import Iterable

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from retro_atlas_etl.config import settings

_MODEL = None


def _get_model():
    global _MODEL  # noqa: PLW0603
    if _MODEL is None:
        from sentence_transformers import SentenceTransformer  # local import

        _MODEL = SentenceTransformer(settings.etl_embeddings_model)
    return _MODEL


def embed_pending() -> int:
    """Compute embeddings for incidents that don't yet have one. Returns count updated."""
    if not settings.etl_embeddings_enabled:
        return 0

    model = _get_model()
    engine = create_engine(settings.database_url, pool_pre_ping=True, future=True)
    with Session(engine) as db:
        rows = db.execute(
            text(
                "SELECT id, title, summary FROM incidents "
                "WHERE embedding IS NULL LIMIT 500"
            )
        ).all()
        if not rows:
            return 0

        texts = [f"{title}\n{summary}" for _id, title, summary in rows]
        vectors = model.encode(texts, normalize_embeddings=True).tolist()

        for (row_id, _, _), vec in zip(rows, vectors, strict=True):
            db.execute(
                text("UPDATE incidents SET embedding = :vec WHERE id = :id"),
                {"vec": vec, "id": row_id},
            )
        db.commit()
    return len(rows)

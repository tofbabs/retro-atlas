"""Prefect flows for the Retro Atlas ETL.

Local run:  python -m retro_atlas_etl.flows
Deploy:     prefect deploy (uses prefect.yaml at repo root once configured)
"""

from __future__ import annotations

from prefect import flow, get_run_logger, task

from retro_atlas_etl.config import settings
from retro_atlas_etl.embeddings import embed_pending
from retro_atlas_etl.normalize import normalize
from retro_atlas_etl.schemas import NormalizedIncident, RawIncident
from retro_atlas_etl.sources import REGISTRY
from retro_atlas_etl.upsert import upsert_incidents


@task(retries=2, retry_delay_seconds=10)
def collect_source(source_name: str) -> list[RawIncident]:
    fetcher = REGISTRY[source_name]
    return fetcher()


@task
def normalize_batch(raw: list[RawIncident]) -> list[NormalizedIncident]:
    seen: set[str] = set()
    out: list[NormalizedIncident] = []
    for item in raw:
        norm = normalize(item)
        if norm.id in seen:
            continue
        seen.add(norm.id)
        out.append(norm)
    return out


@task
def persist(items: list[NormalizedIncident]) -> int:
    return upsert_incidents(items)


@task
def index_embeddings() -> int:
    return embed_pending()


@flow(name="retro-atlas-ingest")
def ingest_flow(sources: list[str] | None = None) -> dict[str, int]:
    logger = get_run_logger()
    to_run = sources or settings.sources
    logger.info("Running sources: %s", to_run)

    raw_all: list[RawIncident] = []
    for src in to_run:
        if src not in REGISTRY:
            logger.warning("Unknown source '%s' — skipping", src)
            continue
        batch = collect_source(src)
        logger.info("Source %s → %d raw incidents", src, len(batch))
        raw_all.extend(batch)

    normalized = normalize_batch(raw_all)
    logger.info("Normalized %d unique incidents", len(normalized))

    written = persist(normalized)
    embedded = index_embeddings()

    return {
        "raw": len(raw_all),
        "normalized": len(normalized),
        "written": written,
        "embedded": embedded,
    }


if __name__ == "__main__":
    result = ingest_flow()
    print(result)

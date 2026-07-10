"""icco/postmortems GitHub-hosted collection."""

from __future__ import annotations

import re
from datetime import date, datetime

import httpx
import yaml

from retro_atlas_etl.config import settings
from retro_atlas_etl.schemas import RawIncident

ICCO_API = "https://api.github.com/repos/icco/postmortems/contents/data"

_DATE_ISO = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
_YEAR = re.compile(r"\b(19|20)\d{2}\b")


def _coerce_date(value) -> date | None:
    if isinstance(value, date):
        return value
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, str):
        try:
            return date.fromisoformat(value.split("T")[0])
        except ValueError:
            return None
    return None


def _extract_date(text: str) -> date | None:
    if m := _DATE_ISO.search(text):
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    if m := _YEAR.search(text):
        return date(int(m.group(0)), 1, 1)
    return None


def _headers() -> dict[str, str]:
    h = {
        "User-Agent": "retro-atlas-etl",
        "Accept": "application/vnd.github.v3+json",
    }
    if settings.github_token:
        h["Authorization"] = f"token {settings.github_token}"
    return h


def fetch_icco(client: httpx.Client | None = None) -> list[RawIncident]:
    owns_client = client is None
    client = client or httpx.Client(timeout=30.0, headers=_headers())
    try:
        resp = client.get(ICCO_API)
        resp.raise_for_status()
        files = [f for f in resp.json() if f["name"].endswith(".md")]

        limit = settings.icco_max_files
        if limit and len(files) > limit:
            files = files[:limit]

        incidents: list[RawIncident] = []
        for f in files:
            file_resp = client.get(f["download_url"])
            if file_resp.status_code >= 400:
                continue
            content = file_resp.text
            parts = content.split("---")
            if len(parts) < 3:
                continue
            try:
                frontmatter = yaml.safe_load(parts[1]) or {}
            except yaml.YAMLError:
                continue
            if not isinstance(frontmatter, dict):
                continue

            body = "---".join(parts[2:]).strip()
            company = (frontmatter.get("company") or "Unknown").strip() or "Unknown"
            product = frontmatter.get("product")
            title = f"{company} — {product}" if product else f"{company} incident"

            categories = frontmatter.get("categories") or []
            category = categories[0] if categories else "General"

            occurred = _coerce_date(frontmatter.get("date")) or _extract_date(body)

            incidents.append(
                RawIncident(
                    source_id="icco",
                    source_url=frontmatter.get("url") or f.get("html_url", ""),
                    source_label="icco/postmortems",
                    external_uid=str(frontmatter.get("uuid") or f["sha"]),
                    company=company,
                    title=title,
                    industry="Tech",
                    category=str(category),
                    impact="medium",
                    occurred_on=occurred,
                    summary=body or "Summary unavailable",
                )
            )
        return incidents
    finally:
        if owns_client:
            client.close()

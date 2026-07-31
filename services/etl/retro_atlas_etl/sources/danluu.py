"""Dan Luu curated postmortem list — port of the previous Node adapter."""

from __future__ import annotations

import re
from datetime import date

import httpx

from retro_atlas_etl.schemas import RawIncident

DANLUU_URL = "https://raw.githubusercontent.com/danluu/post-mortems/master/README.md"

_MONTHS = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]
_MONTH_INDEX = {name: i + 1 for i, name in enumerate(_MONTHS)}

_DATE_MDY = re.compile(r"([A-Z][a-z]+)\s+(\d{1,2})(?:st|nd|rd|th)?,\s+(\d{4})")
_DATE_ISO = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
_YEAR = re.compile(r"\b(19|20)\d{2}\b")


def _extract_date(text: str) -> date | None:
    if m := _DATE_MDY.search(text):
        month = _MONTH_INDEX.get(m.group(1))
        if month:
            return date(int(m.group(3)), month, int(m.group(2)))
    if m := _DATE_ISO.search(text):
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    if m := _YEAR.search(text):
        return date(int(m.group(0)), 1, 1)
    return None


_ENTRY_RE = re.compile(r"^\[([^\]]+)\]\(([^)]+)\)\.\s*(.*)")


def fetch_danluu(client: httpx.Client | None = None) -> list[RawIncident]:
    owns_client = client is None
    client = client or httpx.Client(timeout=30.0)
    try:
        resp = client.get(DANLUU_URL)
        resp.raise_for_status()
        markdown = resp.text
    finally:
        if owns_client:
            client.close()

    incidents: list[RawIncident] = []
    lines = markdown.splitlines()
    current_category = "General"
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("## "):
            current_category = line[3:].strip() or "General"
            i += 1
            continue
        m = _ENTRY_RE.match(line)
        if not m:
            i += 1
            continue
        company_raw = m.group(1).strip() or "Unknown"
        source_url = m.group(2).strip()
        summary_parts = [m.group(3).strip()]

        j = i + 1
        while (
            j < len(lines)
            and (nxt := lines[j].strip())
            and not nxt.startswith("[")
            and not nxt.startswith("##")
        ):
            summary_parts.append(nxt)
            j += 1

        summary = " ".join(p for p in summary_parts if p)
        incidents.append(
            RawIncident(
                source_id="danluu",
                source_url=source_url,
                source_label="Dan Luu list",
                company=company_raw,
                title=f"{company_raw} incident",
                industry="Tech",
                category=current_category,
                impact="medium",
                occurred_on=_extract_date(summary),
                summary=summary,
            )
        )
        i = j
    return incidents

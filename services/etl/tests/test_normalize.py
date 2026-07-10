from datetime import date

import pytest

from retro_atlas_etl.normalize import normalize
from retro_atlas_etl.schemas import RawIncident


@pytest.mark.unit
def test_normalize_generates_stable_id_from_source_and_url() -> None:
    raw = RawIncident(
        source_id="danluu",
        source_url="https://example.com/postmortem",
        source_label="Dan Luu list",
        company="Acme",
        occurred_on=date(2020, 5, 1),
        summary="lorem ipsum" * 20,
        learnings=["a", "b"],
    )
    a = normalize(raw)
    b = normalize(raw)
    assert a.id == b.id
    assert a.id.startswith("danluu-acme-")


@pytest.mark.unit
def test_normalize_defaults_missing_fields() -> None:
    raw = RawIncident(
        source_id="icco",
        source_url="https://example.com/pm2",
        source_label="icco/postmortems",
        company="",
        summary="",
    )
    n = normalize(raw)
    assert n.company == "Unknown"
    assert n.occurred_on == date(2000, 1, 1)
    assert n.impact == "medium"
    assert n.summary == "Summary unavailable"

from retro_atlas_etl.sources.danluu import fetch_danluu
from retro_atlas_etl.sources.icco import fetch_icco

REGISTRY = {
    "danluu": fetch_danluu,
    "icco": fetch_icco,
}

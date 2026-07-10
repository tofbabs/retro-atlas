FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv==0.4.30

COPY services/etl/pyproject.toml ./pyproject.toml
COPY services/etl/retro_atlas_etl ./retro_atlas_etl

RUN uv pip install --system -e .

CMD ["python", "-m", "retro_atlas_etl.flows"]

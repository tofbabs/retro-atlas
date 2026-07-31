from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.config import settings
from app.routes import api_router

logging.basicConfig(level=settings.log_level.upper())

app = FastAPI(
    title="Retro Atlas API",
    version=__version__,
    description="Postmortem knowledge base and incident replay simulator.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/")
def root() -> dict[str, str]:
    return {"service": "retro-atlas-api", "version": __version__}

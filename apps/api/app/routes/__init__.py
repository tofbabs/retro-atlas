from fastapi import APIRouter

from app.routes import health, incidents, me, simulators

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(me.router)
api_router.include_router(incidents.router)
api_router.include_router(simulators.router)

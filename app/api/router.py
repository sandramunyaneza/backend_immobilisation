"""Agrégation de tous les routeurs API."""
from fastapi import APIRouter

from app.api.endpoints import auth, assets, exports, ops, stock, subtypes, system, users

api_router = APIRouter(prefix="/api")

api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(assets.router)
api_router.include_router(subtypes.router)
api_router.include_router(ops.router)
api_router.include_router(stock.router)
api_router.include_router(system.router)
api_router.include_router(exports.router)

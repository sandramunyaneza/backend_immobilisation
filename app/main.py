"""
Point d'entrée FastAPI — API Gestion des Immobilisations.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router

app = FastAPI(
    title="API Immobilisation",
    description="Backend FastAPI pour la gestion des immobilisations",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS pour le frontend React (Vite)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tous les routeurs sous /api
app.include_router(api_router)


@app.get("/")
def home():
    return {"message": "Backend FastAPI Immobilisation fonctionne correctement"}


@app.get("/health")
def health():
    return {"status": "ok", "service": "immobilisation-api"}

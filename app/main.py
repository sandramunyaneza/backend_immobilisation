from fastapi import FastAPI

app = FastAPI(
    title="API Immobilisation",
    description="Backend FastAPI pour la gestion des immobilisations",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Backend FastAPI Immobilisation fonctionne correctement"
    }
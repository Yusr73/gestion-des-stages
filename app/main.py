
from fastapi import FastAPI

app = FastAPI(
    title="Gestion des stages",
    description="API de gestion des stages et des candidatures",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Bienvenue sur l'API Gestion des stages"
    }


@app.get("/health")
def health_check():
    return {
        "status": "ok"
    }

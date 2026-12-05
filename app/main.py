from fastapi import FastAPI

from app.routes.general import router as general_router

app = FastAPI(
    title="Gestion des stages",
    description="API de gestion des stages et des candidatures",
    version="1.0.0"
)

app.include_router(general_router)

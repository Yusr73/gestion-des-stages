from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.general import router as general_router
from app.routes.candidatures import router as candidatures_router

app = FastAPI(
    title="Gestion des stages",
    description="API de gestion des stages et des candidatures",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:4200"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(general_router)
app.include_router(candidatures_router)

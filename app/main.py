from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.exceptions import AppError
from app.routes.general import router as general_router
from app.routes.auth import router as auth_router
from app.routes.offres import router as offres_router
from app.routes.candidatures import router as candidatures_router
from app.routes.journal import router as journal_router
from app.routes.rapports import router as rapports_router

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
app.include_router(auth_router)
app.include_router(offres_router)
app.include_router(candidatures_router)
app.include_router(journal_router)
app.include_router(rapports_router)


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

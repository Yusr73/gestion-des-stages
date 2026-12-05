from fastapi import APIRouter

from app.services.health_service import HealthService

router = APIRouter()
health_service = HealthService()


@router.get("/")
def home():
    return {
        "message": "Bienvenue sur l'API Gestion des stages"
    }


@router.get("/health")
def health_check():
    return health_service.check_health()

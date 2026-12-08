from fastapi import APIRouter

from app.dependencies import auth_service
from app.models.auth import LoginRequest, RegisterRequest

router = APIRouter(prefix="/auth", tags=["Authentification"])


@router.post("/register", status_code=201)
def register(data: RegisterRequest):
    """Inscription publique : uniquement des comptes étudiants."""
    user = auth_service.create_user(data.email, data.password, "ETUDIANT")
    return {"id": user["id"], "email": user["email"], "role": user["role"]}


@router.post("/login")
def login(data: LoginRequest):
    token = auth_service.login(data.email, data.password)
    return {"access_token": token, "token_type": "bearer"}

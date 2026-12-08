from fastapi import Depends, Header

from app.exceptions import AppError
from app.security import decode_token
from app.services.auth_service import AuthService
from app.services.offre_service import OffreService

# Services partagés entre les routes (un seul jeu de données en mémoire)
auth_service = AuthService()
offre_service = OffreService()


def get_current_user(authorization: str | None = Header(default=None)) -> dict:
    """401 si l'utilisateur n'est pas authentifié."""
    if not authorization or not authorization.startswith("Bearer "):
        raise AppError(401, "Authentification requise")
    data = decode_token(authorization.removeprefix("Bearer ").strip())
    user = auth_service.repository.get_by_id(data["sub"]) if data else None
    if user is None:
        raise AppError(401, "Jeton invalide ou expiré")
    return user


def require_role(*roles: str):
    """403 si l'utilisateur authentifié n'a pas le rôle requis."""

    def checker(user: dict = Depends(get_current_user)) -> dict:
        if user["role"] not in roles:
            raise AppError(403, "Droits insuffisants pour cette action")
        return user

    return checker

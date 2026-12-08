import uuid
from datetime import date, timedelta

from app.dependencies import auth_service, offre_service

PDF = b"%PDF-1.4 contenu de test"


def auth_headers(client, email: str, role: str, password: str = "secret123") -> dict:
    """Crée le compte s'il n'existe pas, puis retourne l'en-tête Authorization."""
    if auth_service.repository.get_by_email(email) is None:
        auth_service.create_user(email, password, role)
    token = client.post("/auth/login", json={"email": email, "password": password}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def nouvel_etudiant(client) -> dict:
    return auth_headers(client, f"etu-{uuid.uuid4().hex[:8]}@stages.tn", "ETUDIANT")


def publier_offre(client, rh_headers: dict, jours: int = 10, **champs) -> dict:
    body = {
        "titre": "Stage web",
        "description": "Développement web",
        "entreprise": "ACME",
        "date_limite": (date.today() + timedelta(days=jours)).isoformat(),
        **champs,
    }
    return client.post("/offres", json=body, headers=rh_headers).json()


def offre_expiree() -> dict:
    """Insère directement une offre dont la date limite est dépassée."""
    return offre_service.repository.create(
        "Ancienne offre", "d", "ACME", date.today() - timedelta(days=1), auteur_id=0
    )


def postuler(client, headers: dict, offre_id: int, cv: bytes = PDF, lettre: bytes = b"lettre"):
    return client.post(
        "/candidatures",
        headers=headers,
        data={"offre_id": offre_id},
        files={
            "cv": ("cv.pdf", cv, "application/pdf"),
            "lettre": ("lettre.pdf", lettre, "application/pdf"),
        },
    )

from datetime import date

from app.exceptions import AppError
from app.repositories.candidature_repository import CandidatureRepository
from app.repositories.journal_repository import JournalRepository
from app.repositories.user_repository import UserRepository


class JournalService:
    """US11 : journal de stage. Un stage = une candidature « Acceptée »."""

    def __init__(self):
        self.repository = JournalRepository()
        self.candidature_repository = CandidatureRepository()
        self.user_repository = UserRepository()

    def _get_candidature(self, candidature_id: int) -> dict:
        candidature = self.candidature_repository.get_by_id(candidature_id)
        if candidature is None:
            raise AppError(404, "Stage introuvable")
        return candidature

    def deposer_entree(self, etudiant: dict, candidature_id: int,
                       contenu: str, date_entree: date | None):
        stage = self._get_candidature(candidature_id)
        if stage.get("etudiant_id") != etudiant["id"]:
            raise AppError(403, "Ce stage n'est pas le vôtre")
        if stage["statut"] != "Acceptée":
            raise AppError(409, "Le journal n'est disponible que pour un stage accepté")

        date_entree = date_entree or date.today()
        if date_entree > date.today():
            raise AppError(422, "La date d'une entrée ne peut pas être dans le futur")
        return self.repository.create(candidature_id, etudiant["id"], date_entree, contenu)

    def lire_journal(self, user: dict, candidature_id: int):
        """Lecture réservée à l'étudiant du stage et à son encadrant."""
        stage = self._get_candidature(candidature_id)
        if user["role"] == "ETUDIANT":
            autorise = stage.get("etudiant_id") == user["id"]
        elif user["role"] == "ENCADRANT":
            autorise = self.repository.get_encadrant_id(candidature_id) == user["id"]
        else:
            autorise = False
        if not autorise:
            raise AppError(403, "Accès refusé à ce journal")
        return self.repository.get_by_stage(candidature_id)

    def affecter_encadrant(self, candidature_id: int, encadrant_email: str):
        stage = self._get_candidature(candidature_id)
        if stage["statut"] != "Acceptée":
            raise AppError(409, "Seul un stage accepté peut avoir un encadrant")
        encadrant = self.user_repository.get_by_email(encadrant_email)
        if encadrant is None or encadrant["role"] != "ENCADRANT":
            raise AppError(404, "Encadrant introuvable")
        self.repository.set_encadrant(candidature_id, encadrant["id"])
        return {"candidature_id": candidature_id, "encadrant_id": encadrant["id"],
                "encadrant_email": encadrant["email"]}

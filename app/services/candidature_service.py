from datetime import date

from app.exceptions import AppError
from app.repositories.candidature_repository import CandidatureRepository
from app.repositories.offre_repository import OffreRepository
from app.services.notification_service import NotificationService

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 Mo


class CandidatureService:
    def __init__(self, offre_repository: OffreRepository | None = None):
        self.repository = CandidatureRepository()
        self.offre_repository = offre_repository or OffreRepository()
        self.notification_service = NotificationService()

    def lister_candidatures(self):
        return self.repository.get_all()

    def consulter_candidature(self, candidature_id: int):
        candidature = self.repository.get_by_id(candidature_id)
        if candidature is None:
            return None
        if candidature["statut"] == "Déposée":
            candidature = self.repository.update_status(candidature_id, "En cours")
        return candidature

    def accepter_candidature(self, candidature_id: int):
        candidature = self.repository.get_by_id(candidature_id)
        if candidature is None:
            return None
        if candidature["statut"] != "En cours":
            raise ValueError("Seules les candidatures en cours peuvent être acceptées")
        candidature = self.repository.update_status(candidature_id, "Acceptée")
        self.notification_service.notifier_acceptation(candidature)
        return candidature

    def refuser_candidature(self, candidature_id: int):
        candidature = self.repository.get_by_id(candidature_id)
        if candidature is None:
            return None
        if candidature["statut"] != "En cours":
            raise ValueError("Seules les candidatures en cours peuvent être refusées")
        candidature = self.repository.update_status(candidature_id, "Refusée")
        self.notification_service.notifier_refus(candidature)
        return candidature

    # ------------------------------------------------------------------
    # Sprint 2 — US05 : dépôt d'une candidature
    # ------------------------------------------------------------------
    @staticmethod
    def _verifier_taille(nom: str, contenu: bytes):
        if len(contenu) == 0:
            raise AppError(422, f"Le fichier {nom} est vide")
        if len(contenu) > MAX_FILE_SIZE:
            raise AppError(413, f"Le fichier {nom} dépasse 5 Mo")

    def postuler(self, etudiant: dict, offre_id: int,
                 cv_nom: str, cv_contenu: bytes,
                 lettre_nom: str, lettre_contenu: bytes):
        offre = self.offre_repository.get_by_id(offre_id)
        if offre is None:
            raise AppError(404, "Offre introuvable")
        if offre["date_limite"] < date.today():
            raise AppError(422, "La date limite de cette offre est dépassée")

        self._verifier_taille("CV", cv_contenu)
        if not cv_contenu.startswith(b"%PDF"):
            raise AppError(415, "Le CV doit être au format PDF")
        self._verifier_taille("lettre de motivation", lettre_contenu)

        if self.repository.find(etudiant["id"], offre_id):
            raise AppError(409, "Vous avez déjà postulé à cette offre")

        return self.repository.create(
            etudiant, offre, cv_nom, cv_contenu, lettre_nom, lettre_contenu
        )

    # ------------------------------------------------------------------
    # Sprint 2 — US10 : suivi de l'état par l'étudiant
    # ------------------------------------------------------------------
    def lister_mes_candidatures(self, etudiant: dict):
        return self.repository.get_by_etudiant(etudiant["id"])

    def consulter_statut(self, etudiant: dict, candidature_id: int):
        candidature = self.repository.get_by_id(candidature_id)
        if candidature is None:
            raise AppError(404, "Candidature introuvable")
        if candidature.get("etudiant_id") != etudiant["id"]:
            raise AppError(403, "Accès refusé à cette candidature")
        return candidature

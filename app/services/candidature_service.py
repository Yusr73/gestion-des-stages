from app.repositories.candidature_repository import CandidatureRepository
from app.services.notification_service import NotificationService


class CandidatureService:
    def __init__(self):
        self.repository = CandidatureRepository()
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

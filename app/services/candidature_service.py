from app.repositories.candidature_repository import CandidatureRepository
from app.services.notification_service import NotificationService


class CandidatureService:
    def __init__(self):
        self.repository = CandidatureRepository()
        self.notification_service = NotificationService()

    def consulter_candidature(self, candidature_id: int):
        candidature = self.repository.get_by_id(candidature_id)

        if candidature is None:
            return None

        if candidature["statut"] == "D\u00e9pos\u00e9e":
            candidature = self.repository.update_status(
                candidature_id, "En cours"
            )

        return candidature

    def accepter_candidature(self, candidature_id: int):
        candidature = self.repository.get_by_id(candidature_id)

        if candidature is None:
            return None

        if candidature["statut"] != "En cours":
            raise ValueError(
                "Seules les candidatures en cours peuvent \u00eatre accept\u00e9es"
            )

        candidature = self.repository.update_status(
            candidature_id, "Accept\u00e9e"
        )

        self.notification_service.notifier_acceptation(candidature)

        return candidature

    def refuser_candidature(self, candidature_id: int):
        candidature = self.repository.get_by_id(candidature_id)

        if candidature is None:
            return None

        if candidature["statut"] != "En cours":
            raise ValueError(
                "Seules les candidatures en cours peuvent \u00eatre refus\u00e9es"
            )

        candidature = self.repository.update_status(
            candidature_id, "Refus\u00e9e"
        )

        self.notification_service.notifier_refus(candidature)

        return candidature

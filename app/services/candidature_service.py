from app.repositories.candidature_repository import CandidatureRepository


class CandidatureService:
    def __init__(self):
        self.repository = CandidatureRepository()

    def consulter_candidature(self, candidature_id: int):
        candidature = self.repository.get_by_id(candidature_id)

        if candidature is None:
            return None

        if candidature["statut"] == "Déposée":
            candidature = self.repository.update_status(
                candidature_id, "En cours"
            )

        return candidature

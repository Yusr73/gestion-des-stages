from app.exceptions import AppError
from app.repositories.candidature_repository import CandidatureRepository
from app.repositories.rapport_repository import RapportRepository
from app.services.candidature_service import MAX_FILE_SIZE

STATUT_INITIAL = "À valider"


class RapportService:
    """US12 : dépôt du rapport de stage. Un stage = une candidature « Acceptée »."""

    def __init__(self):
        self.repository = RapportRepository()
        self.candidature_repository = CandidatureRepository()

    def _get_stage_de_l_etudiant(self, etudiant: dict, candidature_id: int) -> dict:
        stage = self.candidature_repository.get_by_id(candidature_id)
        if stage is None:
            raise AppError(404, "Stage introuvable")
        if stage.get("etudiant_id") != etudiant["id"]:
            raise AppError(403, "Ce stage n'est pas le vôtre")
        return stage

    def deposer_rapport(self, etudiant: dict, candidature_id: int, nom: str, contenu: bytes):
        stage = self._get_stage_de_l_etudiant(etudiant, candidature_id)
        if stage["statut"] != "Acceptée":
            raise AppError(409, "Le rapport ne peut être déposé que pour un stage accepté")

        # T2 : taille (la route ne lit jamais plus de MAX_FILE_SIZE + 1 octets)
        if len(contenu) == 0:
            raise AppError(422, "Le rapport est vide")
        if len(contenu) > MAX_FILE_SIZE:
            raise AppError(413, "Le rapport dépasse 5 Mo")
        # T1 : format PDF
        if not contenu.startswith(b"%PDF"):
            raise AppError(415, "Le rapport doit être au format PDF")

        # T3 : chaque dépôt crée une nouvelle version, l'historique est conservé
        return self.repository.create_version(
            candidature_id, etudiant["id"], nom, contenu, STATUT_INITIAL
        )

    def lister_versions(self, etudiant: dict, candidature_id: int):
        self._get_stage_de_l_etudiant(etudiant, candidature_id)
        return self.repository.get_versions(candidature_id)

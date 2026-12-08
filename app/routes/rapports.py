from fastapi import APIRouter, Depends, File, UploadFile

from app.dependencies import require_role
from app.services.candidature_service import MAX_FILE_SIZE
from app.services.rapport_service import RapportService

router = APIRouter(prefix="/stages", tags=["Rapport de stage"])
rapport_service = RapportService()


@router.post("/{candidature_id}/rapport", status_code=201)
async def deposer_rapport(
    candidature_id: int,
    rapport: UploadFile = File(...),
    etudiant: dict = Depends(require_role("ETUDIANT")),
):
    """US12 : dépôt d'un rapport PDF (≤ 5 Mo). Chaque dépôt crée une nouvelle version."""
    # On lit au plus MAX_FILE_SIZE + 1 octets : un fichier énorme n'est pas chargé en mémoire
    contenu = await rapport.read(MAX_FILE_SIZE + 1)
    return rapport_service.deposer_rapport(
        etudiant, candidature_id, rapport.filename or "rapport.pdf", contenu
    )


@router.get("/{candidature_id}/rapport/versions")
def lister_versions(
    candidature_id: int,
    etudiant: dict = Depends(require_role("ETUDIANT")),
):
    """Historique des versions du rapport (la plus ancienne en premier)."""
    return rapport_service.lister_versions(etudiant, candidature_id)

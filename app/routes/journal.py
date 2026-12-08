from fastapi import APIRouter, Depends

from app.dependencies import require_role
from app.models.journal import EncadrantAssign, JournalCreate
from app.services.journal_service import JournalService

router = APIRouter(prefix="/stages", tags=["Journal de stage"])
journal_service = JournalService()


@router.post("/{candidature_id}/journal", status_code=201)
def deposer_entree(
    candidature_id: int,
    data: JournalCreate,
    etudiant: dict = Depends(require_role("ETUDIANT")),
):
    """US11 : l'étudiant dépose une entrée datée dans le journal de son stage."""
    return journal_service.deposer_entree(
        etudiant, candidature_id, data.contenu, data.date_entree
    )


@router.get("/{candidature_id}/journal")
def lire_journal(
    candidature_id: int,
    user: dict = Depends(require_role("ETUDIANT", "ENCADRANT")),
):
    """US11 : lecture réservée à l'étudiant du stage et à son encadrant."""
    return journal_service.lire_journal(user, candidature_id)


@router.put("/{candidature_id}/encadrant")
def affecter_encadrant(
    candidature_id: int,
    data: EncadrantAssign,
    rh: dict = Depends(require_role("RH")),
):
    """Le RH désigne l'encadrant d'un stage (nécessaire pour son droit de lecture)."""
    return journal_service.affecter_encadrant(candidature_id, data.encadrant_email)

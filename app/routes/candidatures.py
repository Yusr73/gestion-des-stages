from fastapi import APIRouter, HTTPException

from app.services.candidature_service import CandidatureService

router = APIRouter(prefix="/candidatures", tags=["Candidatures"])
candidature_service = CandidatureService()


@router.get("/{candidature_id}")
def consulter_candidature(candidature_id: int):
    candidature = candidature_service.consulter_candidature(candidature_id)

    if candidature is None:
        raise HTTPException(
            status_code=404,
            detail="Candidature introuvable"
        )

    return candidature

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


@router.post("/{candidature_id}/accepter")
def accepter_candidature(candidature_id: int):
    try:
        candidature = candidature_service.accepter_candidature(candidature_id)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))

    if candidature is None:
        raise HTTPException(
            status_code=404,
            detail="Candidature introuvable"
        )

    return candidature


@router.post("/{candidature_id}/refuser")
def refuser_candidature(candidature_id: int):
    try:
        candidature = candidature_service.refuser_candidature(candidature_id)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))

    if candidature is None:
        raise HTTPException(
            status_code=404,
            detail="Candidature introuvable"
        )

    return candidature

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.dependencies import offre_service, require_role
from app.services.candidature_service import CandidatureService

router = APIRouter(prefix="/candidatures", tags=["Candidatures"])
candidature_service = CandidatureService(offre_repository=offre_service.repository)

# Dépendances de rôle (US02)
RH_ONLY = [Depends(require_role("RH"))]


# --- Sprint 2 : espace étudiant (déclaré avant "/{candidature_id}") ---
@router.post("", status_code=201)
async def postuler(
    offre_id: int = Form(...),
    cv: UploadFile = File(...),
    lettre: UploadFile = File(...),
    etudiant: dict = Depends(require_role("ETUDIANT")),
):
    return candidature_service.postuler(
        etudiant,
        offre_id,
        cv.filename or "cv.pdf",
        await cv.read(),
        lettre.filename or "lettre",
        await lettre.read(),
    )


@router.get("/me")
def mes_candidatures(etudiant: dict = Depends(require_role("ETUDIANT"))):
    return candidature_service.lister_mes_candidatures(etudiant)


@router.get("/{candidature_id}/statut")
def statut_candidature(
    candidature_id: int, etudiant: dict = Depends(require_role("ETUDIANT"))
):
    return candidature_service.consulter_statut(etudiant, candidature_id)


# --- Sprint 1 : espace RH (désormais protégé par rôle) ---
@router.get("", dependencies=RH_ONLY)
def lister_candidatures():
    return candidature_service.lister_candidatures()


@router.get("/{candidature_id}", dependencies=RH_ONLY)
def consulter_candidature(candidature_id: int):
    candidature = candidature_service.consulter_candidature(candidature_id)
    if candidature is None:
        raise HTTPException(status_code=404, detail="Candidature introuvable")
    return candidature


@router.post("/{candidature_id}/accepter", dependencies=RH_ONLY)
def accepter_candidature(candidature_id: int):
    try:
        candidature = candidature_service.accepter_candidature(candidature_id)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))
    if candidature is None:
        raise HTTPException(status_code=404, detail="Candidature introuvable")
    return candidature


@router.post("/{candidature_id}/refuser", dependencies=RH_ONLY)
def refuser_candidature(candidature_id: int):
    try:
        candidature = candidature_service.refuser_candidature(candidature_id)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))
    if candidature is None:
        raise HTTPException(status_code=404, detail="Candidature introuvable")
    return candidature

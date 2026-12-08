from fastapi import APIRouter, Depends

from app.dependencies import get_current_user, offre_service, require_role
from app.models.offre import OffreCreate

router = APIRouter(prefix="/offres", tags=["Offres"])


@router.post("", status_code=201)
def publier_offre(data: OffreCreate, user: dict = Depends(require_role("RH"))):
    return offre_service.publier_offre(user, **data.model_dump())


@router.get("")
def lister_offres(user: dict = Depends(get_current_user)):
    return offre_service.lister_offres_ouvertes()

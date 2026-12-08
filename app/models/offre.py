from datetime import date

from pydantic import BaseModel

from app.models.auth import NonEmpty


class OffreCreate(BaseModel):
    titre: NonEmpty
    description: NonEmpty
    entreprise: NonEmpty
    date_limite: date

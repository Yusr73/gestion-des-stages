from datetime import date

from pydantic import BaseModel

from app.models.auth import NonEmpty


class JournalCreate(BaseModel):
    """Entrée de journal : la date est optionnelle (aujourd'hui par défaut)."""
    contenu: NonEmpty
    date_entree: date | None = None


class EncadrantAssign(BaseModel):
    encadrant_email: NonEmpty

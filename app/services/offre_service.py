from datetime import date

from app.exceptions import AppError
from app.repositories.offre_repository import OffreRepository


class OffreService:
    def __init__(self):
        self.repository = OffreRepository()

    def publier_offre(self, auteur: dict, titre, description, entreprise, date_limite):
        if date_limite < date.today():
            raise AppError(422, "La date limite est déjà passée")
        return self.repository.create(titre, description, entreprise, date_limite, auteur["id"])

    def lister_offres_ouvertes(self):
        return self.repository.get_open(date.today())

from datetime import date

from app.database import execute, fetch_all, fetch_one, init_db


def _vers_offre(row):
    if row is not None:
        row["date_limite"] = date.fromisoformat(row["date_limite"])
    return row


class OffreRepository:
    def __init__(self):
        init_db()

    def create(self, titre, description, entreprise, date_limite, auteur_id):
        offre_id = execute(
            "INSERT INTO offres (titre, description, entreprise, date_limite, auteur_id) "
            "VALUES (?, ?, ?, ?, ?)",
            (titre, description, entreprise, date_limite.isoformat(), auteur_id),
        )
        return self.get_by_id(offre_id)

    def get_by_id(self, offre_id):
        return _vers_offre(fetch_one("SELECT * FROM offres WHERE id = ?", (offre_id,)))

    def get_open(self, today):
        rows = fetch_all(
            "SELECT * FROM offres WHERE date_limite >= ? ORDER BY date_limite, id",
            (today.isoformat(),),
        )
        return [_vers_offre(r) for r in rows]

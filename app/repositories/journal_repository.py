from app.database import execute, fetch_all, fetch_one, init_db


class JournalRepository:
    def __init__(self):
        init_db()

    # --- Entrées du journal (US11) ---
    def create(self, candidature_id, etudiant_id, date_entree, contenu):
        entree_id = execute(
            "INSERT INTO journal_entrees (candidature_id, etudiant_id, date_entree, contenu) "
            "VALUES (?, ?, ?, ?)",
            (candidature_id, etudiant_id, date_entree.isoformat(), contenu),
        )
        return fetch_one("SELECT * FROM journal_entrees WHERE id = ?", (entree_id,))

    def get_by_stage(self, candidature_id):
        return fetch_all(
            "SELECT * FROM journal_entrees WHERE candidature_id = ? ORDER BY date_entree, id",
            (candidature_id,),
        )

    # --- Encadrant d'un stage ---
    def set_encadrant(self, candidature_id, encadrant_id):
        execute(
            "INSERT OR REPLACE INTO stage_encadrants (candidature_id, encadrant_id) VALUES (?, ?)",
            (candidature_id, encadrant_id),
        )

    def get_encadrant_id(self, candidature_id):
        row = fetch_one(
            "SELECT encadrant_id FROM stage_encadrants WHERE candidature_id = ?",
            (candidature_id,),
        )
        return row["encadrant_id"] if row else None

from datetime import datetime

from app.database import execute, fetch_all, fetch_one, init_db


class RapportRepository:
    def __init__(self):
        init_db()

    def create_version(self, candidature_id, etudiant_id, nom_fichier, contenu, statut):
        """Crée une nouvelle version (numéro = dernière version + 1) sans toucher aux précédentes.

        Le numéro est calculé dans la requête d'insertion elle-même et protégé par la
        contrainte UNIQUE (candidature_id, version) : pas de doublon de version.
        """
        rapport_id = execute(
            "INSERT INTO rapports (candidature_id, etudiant_id, version, nom_fichier, statut, date_depot) "
            "VALUES (?, ?, (SELECT COALESCE(MAX(version), 0) + 1 FROM rapports WHERE candidature_id = ?), ?, ?, ?)",
            (candidature_id, etudiant_id, candidature_id, nom_fichier, statut,
             datetime.now().isoformat(timespec="seconds")),
        )
        # Contenu du PDF stocké à part pour ne pas être renvoyé par l'API
        execute(
            "INSERT INTO rapport_fichiers (rapport_id, contenu) VALUES (?, ?)",
            (rapport_id, contenu),
        )
        return self.get_by_id(rapport_id)

    def get_by_id(self, rapport_id):
        return fetch_one("SELECT * FROM rapports WHERE id = ?", (rapport_id,))

    def get_versions(self, candidature_id):
        return fetch_all(
            "SELECT * FROM rapports WHERE candidature_id = ? ORDER BY version",
            (candidature_id,),
        )

    def get_contenu(self, rapport_id):
        row = fetch_one("SELECT contenu FROM rapport_fichiers WHERE rapport_id = ?", (rapport_id,))
        return row["contenu"] if row else None

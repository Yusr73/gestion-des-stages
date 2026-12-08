from app.database import execute, fetch_all, fetch_one, init_db

SEED = [
    ("Etudiant 1", "Stage développeur", "Déposée"),
    ("Etudiant 2", "Stage réseau", "Acceptée"),
    ("Etudiant 3", "Stage logiciel", "Refusée"),
    ("Etudiant 4", "Stage cybersécurité", "En cours"),
    ("Etudiant 5", "Stage informatique", "En cours"),
]


class CandidatureRepository:
    def __init__(self):
        init_db()
        # Données de démonstration du Sprint 1, insérées une seule fois
        if fetch_one("SELECT id FROM candidatures LIMIT 1") is None:
            for etudiant, offre, statut in SEED:
                execute(
                    "INSERT INTO candidatures (etudiant, offre, statut) VALUES (?, ?, ?)",
                    (etudiant, offre, statut),
                )

    def get_all(self):
        return fetch_all("SELECT * FROM candidatures ORDER BY id")

    def get_by_id(self, candidature_id):
        return fetch_one("SELECT * FROM candidatures WHERE id = ?", (candidature_id,))

    def update_status(self, candidature_id, statut):
        execute("UPDATE candidatures SET statut = ? WHERE id = ?", (statut, candidature_id))
        return self.get_by_id(candidature_id)

    # --- Sprint 2 ---
    def create(self, etudiant, offre, cv_nom, cv_contenu, lettre_nom, lettre_contenu):
        candidature_id = execute(
            "INSERT INTO candidatures (etudiant, etudiant_id, offre, offre_id, statut, cv, lettre) "
            "VALUES (?, ?, ?, ?, 'Déposée', ?, ?)",
            (etudiant["email"], etudiant["id"], offre["titre"], offre["id"], cv_nom, lettre_nom),
        )
        # Contenu des fichiers stocké à part pour ne pas être renvoyé par l'API
        execute(
            "INSERT INTO fichiers (candidature_id, cv, lettre) VALUES (?, ?, ?)",
            (candidature_id, cv_contenu, lettre_contenu),
        )
        return self.get_by_id(candidature_id)

    def find(self, etudiant_id, offre_id):
        return fetch_one(
            "SELECT * FROM candidatures WHERE etudiant_id = ? AND offre_id = ?",
            (etudiant_id, offre_id),
        )

    def get_by_etudiant(self, etudiant_id):
        return fetch_all(
            "SELECT * FROM candidatures WHERE etudiant_id = ? ORDER BY id", (etudiant_id,)
        )

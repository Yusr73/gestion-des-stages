class CandidatureRepository:
    def __init__(self):
        self.candidatures = {
            1: {"id": 1, "etudiant": "Etudiant 1", "offre": "Stage développeur", "statut": "Déposée"},
            2: {"id": 2, "etudiant": "Etudiant 2", "offre": "Stage réseau", "statut": "Acceptée"},
            3: {"id": 3, "etudiant": "Etudiant 3", "offre": "Stage logiciel", "statut": "Refusée"},
            4: {"id": 4, "etudiant": "Etudiant 4", "offre": "Stage cybersécurité", "statut": "En cours"},
            5: {"id": 5, "etudiant": "Etudiant 5", "offre": "Stage informatique", "statut": "En cours"},
        }

    def get_all(self):
        return list(self.candidatures.values())

    def get_by_id(self, candidature_id):
        return self.candidatures.get(candidature_id)

    def update_status(self, candidature_id, statut):
        candidature = self.candidatures.get(candidature_id)
        if candidature:
            candidature["statut"] = statut
        return candidature

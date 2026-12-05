class CandidatureRepository:
    def __init__(self):
        self.candidatures = {
            1: {
                "id": 1,
                "etudiant": "Etudiant 1",
                "offre": "Stage d\u00e9veloppeur",
                "statut": "D\u00e9pos\u00e9e"
            },
            2: {
                "id": 2,
                "etudiant": "Etudiant 2",
                "offre": "Stage r\u00e9seau",
                "statut": "Accept\u00e9e"
            },
            3: {
                "id": 3,
                "etudiant": "Etudiant 3",
                "offre": "Stage logiciel",
                "statut": "Refus\u00e9e"
            },
            4: {
                "id": 4,
                "etudiant": "Etudiant 4",
                "offre": "Stage cybers\u00e9curit\u00e9",
                "statut": "En cours"
            },
            5: {
                "id": 5,
                "etudiant": "Etudiant 5",
                "offre": "Stage informatique",
                "statut": "En cours"
            },
        }

    def get_by_id(self, candidature_id: int):
        return self.candidatures.get(candidature_id)

    def update_status(self, candidature_id: int, statut: str):
        candidature = self.candidatures.get(candidature_id)
        if candidature:
            candidature["statut"] = statut
        return candidature

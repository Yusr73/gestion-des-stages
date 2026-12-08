"""US03 (publication d'une offre) et US04 (consultation de la liste)."""
from datetime import date

from fastapi.testclient import TestClient

from app.main import app
from tests.helpers import auth_headers, nouvel_etudiant, offre_expiree, publier_offre

client = TestClient(app)
RH = auth_headers(client, "rh.offres@stages.tn", "RH")

COMPLET = {"titre": "t", "description": "d", "entreprise": "e", "date_limite": "2099-12-31"}


# --- US03 ---------------------------------------------------------------
def test_publication_valide():
    r = client.post("/offres", headers=RH, json={**COMPLET, "titre": "Stage web"})
    assert r.status_code == 201
    assert r.json()["titre"] == "Stage web"


def test_champs_obligatoires():
    for champ in ("titre", "description", "entreprise", "date_limite"):
        body = {k: v for k, v in COMPLET.items() if k != champ}
        assert client.post("/offres", headers=RH, json=body).status_code == 422, champ


def test_champ_vide_refuse():
    assert client.post("/offres", headers=RH, json={**COMPLET, "titre": "   "}).status_code == 422


def test_date_limite_passee_refusee():
    r = client.post("/offres", headers=RH, json={**COMPLET, "date_limite": "2000-01-01"})
    assert r.status_code == 422


def test_date_limite_aujourd_hui_acceptee():
    r = client.post("/offres", headers=RH, json={**COMPLET, "date_limite": date.today().isoformat()})
    assert r.status_code == 201


def test_offre_publiee_apparait_dans_la_liste():
    etu = nouvel_etudiant(client)
    offre = publier_offre(client, RH, titre="Visible")
    ids = [o["id"] for o in client.get("/offres", headers=etu).json()]
    assert offre["id"] in ids


# --- US04 ---------------------------------------------------------------
def test_liste_affiche_titre_entreprise_date_limite():
    etu = nouvel_etudiant(client)
    offre = publier_offre(client, RH, titre="Stage data", entreprise="Orange")
    trouvee = next(o for o in client.get("/offres", headers=etu).json() if o["id"] == offre["id"])
    assert trouvee["titre"] == "Stage data"
    assert trouvee["entreprise"] == "Orange"
    assert trouvee["date_limite"]


def test_offres_expirees_exclues_de_la_liste():
    etu = nouvel_etudiant(client)
    expiree = offre_expiree()
    ouverte = publier_offre(client, RH)
    ids = [o["id"] for o in client.get("/offres", headers=etu).json()]
    assert ouverte["id"] in ids
    assert expiree["id"] not in ids

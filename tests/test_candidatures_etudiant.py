"""US05 (dépôt d'une candidature) et US10 (suivi de l'état)."""
from fastapi.testclient import TestClient

from app.main import app
from app.services.candidature_service import MAX_FILE_SIZE
from tests.helpers import (PDF, auth_headers, nouvel_etudiant, offre_expiree,
                           postuler, publier_offre)

client = TestClient(app)
RH = auth_headers(client, "rh.cand@stages.tn", "RH")


# --- US05 ---------------------------------------------------------------
def test_depot_valide_statut_initial_deposee():
    etu, offre = nouvel_etudiant(client), publier_offre(client, RH)
    r = postuler(client, etu, offre["id"])
    assert r.status_code == 201
    assert r.json()["statut"] == "Déposée"
    assert r.json()["offre_id"] == offre["id"]


def test_reponse_ne_contient_pas_le_contenu_des_fichiers():
    etu, offre = nouvel_etudiant(client), publier_offre(client, RH)
    corps = postuler(client, etu, offre["id"]).json()
    assert corps["cv"] == "cv.pdf"
    assert "cv_contenu" not in corps


def test_cv_non_pdf_refuse():
    etu, offre = nouvel_etudiant(client), publier_offre(client, RH)
    assert postuler(client, etu, offre["id"], cv=b"simple texte").status_code == 415


def test_cv_trop_gros_refuse():
    etu, offre = nouvel_etudiant(client), publier_offre(client, RH)
    gros = b"%PDF" + b"0" * MAX_FILE_SIZE
    assert postuler(client, etu, offre["id"], cv=gros).status_code == 413


def test_cv_de_5_mo_exactement_accepte():
    etu, offre = nouvel_etudiant(client), publier_offre(client, RH)
    limite = b"%PDF" + b"0" * (MAX_FILE_SIZE - 4)
    assert postuler(client, etu, offre["id"], cv=limite).status_code == 201


def test_lettre_trop_grosse_refusee():
    etu, offre = nouvel_etudiant(client), publier_offre(client, RH)
    r = postuler(client, etu, offre["id"], lettre=b"0" * (MAX_FILE_SIZE + 1))
    assert r.status_code == 413


def test_lettre_obligatoire():
    etu, offre = nouvel_etudiant(client), publier_offre(client, RH)
    r = client.post("/candidatures", headers=etu, data={"offre_id": offre["id"]},
                    files={"cv": ("cv.pdf", PDF, "application/pdf")})
    assert r.status_code == 422


def test_une_seule_candidature_par_offre():
    etu, offre = nouvel_etudiant(client), publier_offre(client, RH)
    assert postuler(client, etu, offre["id"]).status_code == 201
    assert postuler(client, etu, offre["id"]).status_code == 409


def test_candidatures_a_deux_offres_differentes_possibles():
    etu = nouvel_etudiant(client)
    o1, o2 = publier_offre(client, RH), publier_offre(client, RH, titre="Autre")
    assert postuler(client, etu, o1["id"]).status_code == 201
    assert postuler(client, etu, o2["id"]).status_code == 201


def test_deux_etudiants_sur_la_meme_offre():
    e1, e2, offre = nouvel_etudiant(client), nouvel_etudiant(client), publier_offre(client, RH)
    assert postuler(client, e1, offre["id"]).status_code == 201
    assert postuler(client, e2, offre["id"]).status_code == 201


def test_offre_inconnue_404():
    assert postuler(client, nouvel_etudiant(client), 99999).status_code == 404


def test_offre_expiree_refusee():
    r = postuler(client, nouvel_etudiant(client), offre_expiree()["id"])
    assert r.status_code == 422


def test_depot_sans_connexion_401():
    assert client.post("/candidatures", data={"offre_id": 1}).status_code == 401


# --- US10 ---------------------------------------------------------------
def test_statut_suit_l_etat_reel_de_la_candidature():
    etu, offre = nouvel_etudiant(client), publier_offre(client, RH)
    cid = postuler(client, etu, offre["id"]).json()["id"]
    url = f"/candidatures/{cid}/statut"

    assert client.get(url, headers=etu).json()["statut"] == "Déposée"
    client.get(f"/candidatures/{cid}", headers=RH)  # la RH consulte
    assert client.get(url, headers=etu).json()["statut"] == "En cours"
    client.post(f"/candidatures/{cid}/accepter", headers=RH)
    assert client.get(url, headers=etu).json()["statut"] == "Acceptée"


def test_statut_refusee():
    etu, offre = nouvel_etudiant(client), publier_offre(client, RH)
    cid = postuler(client, etu, offre["id"]).json()["id"]
    client.get(f"/candidatures/{cid}", headers=RH)
    client.post(f"/candidatures/{cid}/refuser", headers=RH)
    assert client.get(f"/candidatures/{cid}/statut", headers=etu).json()["statut"] == "Refusée"


def test_etudiant_ne_voit_que_ses_candidatures():
    e1, e2, offre = nouvel_etudiant(client), nouvel_etudiant(client), publier_offre(client, RH)
    mienne = postuler(client, e1, offre["id"]).json()
    autre = postuler(client, e2, offre["id"]).json()

    ids = [c["id"] for c in client.get("/candidatures/me", headers=e1).json()]
    assert ids == [mienne["id"]]
    assert client.get(f"/candidatures/{autre['id']}/statut", headers=e1).status_code == 403


def test_statut_candidature_inconnue_404():
    assert client.get("/candidatures/99999/statut", headers=nouvel_etudiant(client)).status_code == 404


def test_statut_sans_connexion_401():
    assert client.get("/candidatures/1/statut").status_code == 401


def test_rh_ne_peut_pas_utiliser_les_routes_de_suivi_etudiant():
    assert client.get("/candidatures/me", headers=RH).status_code == 403

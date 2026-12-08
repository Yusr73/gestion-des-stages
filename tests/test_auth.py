"""US02 — Authentification et droits par rôle."""
from fastapi.testclient import TestClient

from app.main import app
from tests.helpers import auth_headers, nouvel_etudiant, postuler, publier_offre

client = TestClient(app)
RH = auth_headers(client, "rh.auth@stages.tn", "RH")


def test_register_cree_un_compte_etudiant():
    r = client.post("/auth/register", json={"email": "nouveau@stages.tn", "password": "secret123"})
    assert r.status_code == 201
    assert r.json()["role"] == "ETUDIANT"
    assert "password" not in r.json() and "password_hash" not in r.json()


def test_register_email_deja_utilise():
    body = {"email": "doublon@stages.tn", "password": "secret123"}
    client.post("/auth/register", json=body)
    assert client.post("/auth/register", json=body).status_code == 409


def test_login_valide_retourne_un_jeton():
    client.post("/auth/register", json={"email": "login@stages.tn", "password": "secret123"})
    r = client.post("/auth/login", json={"email": "login@stages.tn", "password": "secret123"})
    assert r.status_code == 200
    assert r.json()["access_token"]


def test_login_mauvais_mot_de_passe():
    client.post("/auth/register", json={"email": "mdp@stages.tn", "password": "secret123"})
    r = client.post("/auth/login", json={"email": "mdp@stages.tn", "password": "faux"})
    assert r.status_code == 401


def test_login_utilisateur_inconnu():
    r = client.post("/auth/login", json={"email": "inconnu@stages.tn", "password": "x"})
    assert r.status_code == 401


def test_acces_sans_connexion_401():
    assert client.get("/offres").status_code == 401
    assert client.get("/candidatures").status_code == 401
    assert client.post("/candidatures/4/accepter").status_code == 401


def test_jeton_invalide_401():
    r = client.get("/offres", headers={"Authorization": "Bearer n-importe-quoi"})
    assert r.status_code == 401


def test_etudiant_ne_peut_pas_accepter_ni_refuser_403():
    etu = nouvel_etudiant(client)
    assert client.post("/candidatures/1/accepter", headers=etu).status_code == 403
    assert client.post("/candidatures/1/refuser", headers=etu).status_code == 403


def test_etudiant_ne_peut_pas_lister_les_candidatures_rh_403():
    etu = nouvel_etudiant(client)
    assert client.get("/candidatures", headers=etu).status_code == 403


def test_etudiant_ne_peut_pas_publier_une_offre_403():
    etu = nouvel_etudiant(client)
    r = client.post("/offres", headers=etu, json={
        "titre": "t", "description": "d", "entreprise": "e", "date_limite": "2099-01-01"})
    assert r.status_code == 403


def test_rh_ne_peut_pas_postuler_403():
    offre = publier_offre(client, RH)
    assert postuler(client, RH, offre["id"]).status_code == 403

"""US11 : dépôt du journal de stage et droits de lecture (GDS-54, GDS-55, GDS-56)."""
from datetime import date, timedelta

from fastapi.testclient import TestClient

from app.main import app
from tests.helpers import (auth_headers, nouvel_etudiant, postuler,
                           publier_offre)

client = TestClient(app)
RH = auth_headers(client, "rh.journal@stages.tn", "RH")
ENCADRANT = auth_headers(client, "encadrant.j@stages.tn", "ENCADRANT")
AUTRE_ENCADRANT = auth_headers(client, "autre.encadrant.j@stages.tn", "ENCADRANT")


def stage_accepte(etu=None):
    """Retourne (en-têtes étudiant, id du stage) pour une candidature acceptée."""
    etu = etu or nouvel_etudiant(client)
    offre = publier_offre(client, RH)
    cid = postuler(client, etu, offre["id"]).json()["id"]
    client.get(f"/candidatures/{cid}", headers=RH)
    client.post(f"/candidatures/{cid}/accepter", headers=RH)
    return etu, cid


def affecter(cid, email="encadrant.j@stages.tn"):
    return client.put(f"/stages/{cid}/encadrant", json={"encadrant_email": email}, headers=RH)


def deposer(etu, cid, **corps):
    return client.post(f"/stages/{cid}/journal", json={"contenu": "Travail du jour", **corps}, headers=etu)


# --- Dépôt (GDS-55) ----------------------------------------------------------
def test_depot_entree_datee_liee_au_stage():
    etu, cid = stage_accepte()
    hier = (date.today() - timedelta(days=1)).isoformat()
    r = deposer(etu, cid, date_entree=hier)
    assert r.status_code == 201
    assert r.json()["candidature_id"] == cid
    assert r.json()["date_entree"] == hier
    assert r.json()["contenu"] == "Travail du jour"


def test_date_par_defaut_aujourd_hui():
    etu, cid = stage_accepte()
    assert deposer(etu, cid).json()["date_entree"] == date.today().isoformat()


def test_date_future_refusee():
    etu, cid = stage_accepte()
    demain = (date.today() + timedelta(days=1)).isoformat()
    assert deposer(etu, cid, date_entree=demain).status_code == 422


def test_contenu_vide_ou_date_invalide_refuses():
    etu, cid = stage_accepte()
    assert deposer(etu, cid, contenu="   ").status_code == 422
    assert deposer(etu, cid, date_entree="pas-une-date").status_code == 422


def test_depot_dans_le_journal_d_un_autre_etudiant_403():
    _, cid = stage_accepte()
    intrus = nouvel_etudiant(client)
    assert deposer(intrus, cid).status_code == 403


def test_depot_stage_inconnu_404():
    assert deposer(nouvel_etudiant(client), 999999).status_code == 404


def test_depot_refuse_si_candidature_non_acceptee():
    etu = nouvel_etudiant(client)
    cid = postuler(client, etu, publier_offre(client, RH)["id"]).json()["id"]
    assert deposer(etu, cid).status_code == 409


def test_depot_reserve_aux_etudiants():
    _, cid = stage_accepte()
    assert deposer(RH, cid).status_code == 403
    assert deposer(ENCADRANT, cid).status_code == 403
    assert client.post(f"/stages/{cid}/journal", json={"contenu": "x"}).status_code == 401


# --- Lecture (GDS-56) --------------------------------------------------------
def test_etudiant_lit_son_journal_trie_par_date():
    etu, cid = stage_accepte()
    j = lambda n: (date.today() - timedelta(days=n)).isoformat()
    deposer(etu, cid, date_entree=j(0), contenu="C")
    deposer(etu, cid, date_entree=j(2), contenu="A")
    deposer(etu, cid, date_entree=j(1), contenu="B")
    r = client.get(f"/stages/{cid}/journal", headers=etu)
    assert r.status_code == 200
    assert [e["contenu"] for e in r.json()] == ["A", "B", "C"]


def test_encadrant_affecte_peut_lire():
    etu, cid = stage_accepte()
    deposer(etu, cid)
    assert affecter(cid).status_code == 200
    r = client.get(f"/stages/{cid}/journal", headers=ENCADRANT)
    assert r.status_code == 200 and len(r.json()) == 1


def test_encadrant_non_affecte_ne_peut_pas_lire():
    etu, cid = stage_accepte()
    affecter(cid)
    assert client.get(f"/stages/{cid}/journal", headers=AUTRE_ENCADRANT).status_code == 403


def test_encadrant_sans_affectation_ne_peut_pas_lire():
    _, cid = stage_accepte()
    assert client.get(f"/stages/{cid}/journal", headers=ENCADRANT).status_code == 403


def test_autre_etudiant_ne_peut_pas_lire():
    _, cid = stage_accepte()
    assert client.get(f"/stages/{cid}/journal", headers=nouvel_etudiant(client)).status_code == 403


def test_rh_ne_peut_pas_lire_le_journal():
    etu, cid = stage_accepte()
    deposer(etu, cid)
    assert client.get(f"/stages/{cid}/journal", headers=RH).status_code == 403


def test_lecture_sans_connexion_401_et_stage_inconnu_404():
    _, cid = stage_accepte()
    assert client.get(f"/stages/{cid}/journal").status_code == 401
    assert client.get("/stages/999999/journal", headers=nouvel_etudiant(client)).status_code == 404


def test_journaux_de_deux_stages_separes():
    etu1, cid1 = stage_accepte()
    etu2, cid2 = stage_accepte()
    deposer(etu1, cid1, contenu="journal 1")
    deposer(etu2, cid2, contenu="journal 2")
    assert [e["contenu"] for e in client.get(f"/stages/{cid1}/journal", headers=etu1).json()] == ["journal 1"]


# --- Affectation de l'encadrant ---------------------------------------------
def test_affectation_reservee_au_rh():
    etu, cid = stage_accepte()
    r = client.put(f"/stages/{cid}/encadrant", json={"encadrant_email": "encadrant.j@stages.tn"}, headers=etu)
    assert r.status_code == 403


def test_affectation_encadrant_inconnu_ou_mauvais_role():
    etu, cid = stage_accepte()
    assert affecter(cid, "inconnu@stages.tn").status_code == 404
    auth_headers(client, "simple.etu@stages.tn", "ETUDIANT")
    assert affecter(cid, "simple.etu@stages.tn").status_code == 404


def test_affectation_refusee_si_stage_non_accepte():
    etu = nouvel_etudiant(client)
    cid = postuler(client, etu, publier_offre(client, RH)["id"]).json()["id"]
    assert affecter(cid).status_code == 409

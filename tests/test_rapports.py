"""US12 : dépôt du rapport de stage (GDS-57 upload, GDS-58 taille, GDS-59 versions, GDS-60 tests)."""
from fastapi.testclient import TestClient

from app.main import app
from app.repositories.rapport_repository import RapportRepository
from app.services.candidature_service import MAX_FILE_SIZE
from tests.helpers import (PDF, auth_headers, nouvel_etudiant, postuler,
                           publier_offre)

client = TestClient(app)
RH = auth_headers(client, "rh.rapport@stages.tn", "RH")
ENCADRANT = auth_headers(client, "encadrant.r@stages.tn", "ENCADRANT")


def stage_accepte(etu=None):
    etu = etu or nouvel_etudiant(client)
    cid = postuler(client, etu, publier_offre(client, RH)["id"]).json()["id"]
    client.get(f"/candidatures/{cid}", headers=RH)
    client.post(f"/candidatures/{cid}/accepter", headers=RH)
    return etu, cid


def deposer(etu, cid, contenu: bytes = PDF, nom: str = "rapport.pdf"):
    return client.post(
        f"/stages/{cid}/rapport",
        headers=etu,
        files={"rapport": (nom, contenu, "application/pdf")},
    )


# --- T1 : upload PDF associé au bon stage (GDS-57) ---------------------------
def test_depot_pdf_associe_au_stage_statut_a_valider():
    etu, cid = stage_accepte()
    r = deposer(etu, cid)
    assert r.status_code == 201
    corps = r.json()
    assert corps["candidature_id"] == cid
    assert corps["nom_fichier"] == "rapport.pdf"
    assert corps["statut"] == "À valider"
    assert corps["date_depot"]


def test_reponse_ne_contient_pas_le_contenu_du_fichier():
    etu, cid = stage_accepte()
    corps = deposer(etu, cid).json()
    assert "contenu" not in corps


def test_contenu_du_pdf_est_enregistre():
    etu, cid = stage_accepte()
    rapport_id = deposer(etu, cid, b"%PDF-1.4 mon rapport").json()["id"]
    assert RapportRepository().get_contenu(rapport_id) == b"%PDF-1.4 mon rapport"


def test_fichier_non_pdf_refuse_415():
    etu, cid = stage_accepte()
    assert deposer(etu, cid, b"juste du texte", "rapport.pdf").status_code == 415


def test_fichier_vide_refuse_422():
    etu, cid = stage_accepte()
    assert deposer(etu, cid, b"").status_code == 422


def test_fichier_manquant_422():
    etu, cid = stage_accepte()
    assert client.post(f"/stages/{cid}/rapport", headers=etu).status_code == 422


# --- T2 : limite de 5 Mo (GDS-58) --------------------------------------------
def test_pdf_de_5_mo_exactement_accepte():
    etu, cid = stage_accepte()
    contenu = b"%PDF" + b"0" * (MAX_FILE_SIZE - 4)
    assert len(contenu) == MAX_FILE_SIZE
    assert deposer(etu, cid, contenu).status_code == 201


def test_pdf_depassant_5_mo_refuse_413():
    etu, cid = stage_accepte()
    contenu = b"%PDF" + b"0" * (MAX_FILE_SIZE - 3)
    assert len(contenu) == MAX_FILE_SIZE + 1
    assert deposer(etu, cid, contenu).status_code == 413


def test_fichier_refuse_ne_cree_pas_de_version():
    etu, cid = stage_accepte()
    deposer(etu, cid, b"%PDF" + b"0" * MAX_FILE_SIZE)  # trop gros
    assert client.get(f"/stages/{cid}/rapport/versions", headers=etu).json() == []


# --- T3 : versions (GDS-59) --------------------------------------------------
def test_nouveau_depot_cree_une_nouvelle_version():
    etu, cid = stage_accepte()
    v1 = deposer(etu, cid, b"%PDF-v1", "rapport_v1.pdf").json()
    v2 = deposer(etu, cid, b"%PDF-v2", "rapport_v2.pdf").json()
    v3 = deposer(etu, cid, b"%PDF-v3", "rapport_v3.pdf").json()
    assert (v1["version"], v2["version"], v3["version"]) == (1, 2, 3)
    assert len({v1["id"], v2["id"], v3["id"]}) == 3


def test_historique_conserve_et_contenus_distincts():
    etu, cid = stage_accepte()
    id1 = deposer(etu, cid, b"%PDF-premiere", "a.pdf").json()["id"]
    id2 = deposer(etu, cid, b"%PDF-seconde", "b.pdf").json()["id"]
    versions = client.get(f"/stages/{cid}/rapport/versions", headers=etu).json()
    assert [v["version"] for v in versions] == [1, 2]
    assert [v["nom_fichier"] for v in versions] == ["a.pdf", "b.pdf"]
    assert all(v["statut"] == "À valider" for v in versions)
    repo = RapportRepository()
    assert repo.get_contenu(id1) == b"%PDF-premiere"  # non écrasée
    assert repo.get_contenu(id2) == b"%PDF-seconde"


def test_versions_independantes_par_stage():
    etu1, cid1 = stage_accepte()
    etu2, cid2 = stage_accepte()
    deposer(etu1, cid1)
    deposer(etu1, cid1)
    assert deposer(etu2, cid2).json()["version"] == 1


def test_meme_etudiant_deux_stages_versions_separees():
    etu, cid1 = stage_accepte()
    _, cid2 = stage_accepte(etu)
    deposer(etu, cid1)
    deposer(etu, cid1)
    assert deposer(etu, cid2).json()["version"] == 1


# --- Droits et cas d'erreur --------------------------------------------------
def test_depot_dans_le_stage_d_un_autre_etudiant_403():
    _, cid = stage_accepte()
    assert deposer(nouvel_etudiant(client), cid).status_code == 403


def test_depot_stage_inconnu_404():
    assert deposer(nouvel_etudiant(client), 999999).status_code == 404


def test_depot_refuse_si_candidature_non_acceptee_409():
    etu = nouvel_etudiant(client)
    cid = postuler(client, etu, publier_offre(client, RH)["id"]).json()["id"]
    assert deposer(etu, cid).status_code == 409


def test_depot_sans_connexion_401_et_roles_non_etudiants_403():
    etu, cid = stage_accepte()
    url = f"/stages/{cid}/rapport"
    assert client.post(url, files={"rapport": ("r.pdf", PDF)}).status_code == 401
    assert deposer(RH, cid).status_code == 403
    assert deposer(ENCADRANT, cid).status_code == 403


def test_historique_visible_seulement_par_l_etudiant_du_stage():
    etu, cid = stage_accepte()
    deposer(etu, cid)
    url = f"/stages/{cid}/rapport/versions"
    assert client.get(url, headers=etu).status_code == 200
    assert client.get(url, headers=nouvel_etudiant(client)).status_code == 403
    assert client.get(url, headers=RH).status_code == 403
    assert client.get(url).status_code == 401
    assert client.get("/stages/999999/rapport/versions", headers=etu).status_code == 404

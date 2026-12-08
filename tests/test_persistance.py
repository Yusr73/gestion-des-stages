"""Les données doivent survivre à un redémarrage (nouvelles instances = nouveau démarrage)."""
from datetime import date, timedelta

from app.repositories.candidature_repository import CandidatureRepository
from app.repositories.offre_repository import OffreRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService


def test_utilisateur_persiste_apres_redemarrage():
    AuthService().create_user("persist@stages.tn", "secret123", "ETUDIANT")
    user = UserRepository().get_by_email("persist@stages.tn")  # "redémarrage"
    assert user is not None and user["role"] == "ETUDIANT"
    assert AuthService().login("persist@stages.tn", "secret123")


def test_offre_persiste_apres_redemarrage():
    limite = date.today() + timedelta(days=5)
    cree = OffreRepository().create("Stage persistant", "d", "ACME", limite, 1)
    relue = OffreRepository().get_by_id(cree["id"])
    assert relue["titre"] == "Stage persistant"
    assert relue["date_limite"] == limite


def test_candidature_et_fichiers_persistent_apres_redemarrage():
    repo = CandidatureRepository()
    etudiant = {"id": 77, "email": "p@stages.tn"}
    offre = {"id": 88, "titre": "Stage P"}
    cree = repo.create(etudiant, offre, "cv.pdf", b"%PDF-contenu", "l.txt", b"lettre")

    relue = CandidatureRepository().get_by_id(cree["id"])
    assert relue["statut"] == "Déposée" and relue["offre_id"] == 88
    from app.database import fetch_one
    fichiers = fetch_one("SELECT * FROM fichiers WHERE candidature_id = ?", (cree["id"],))
    assert fichiers["cv"] == b"%PDF-contenu"


def test_donnees_de_demo_inserees_une_seule_fois():
    avant = len(CandidatureRepository().get_all())
    apres = len(CandidatureRepository().get_all())  # nouvelle instance
    assert avant == apres
    assert [c["etudiant"] for c in CandidatureRepository().get_all()[:5]] == [
        f"Etudiant {i}" for i in range(1, 6)]


def test_compte_rh_du_env_non_duplique_au_redemarrage(monkeypatch):
    monkeypatch.setenv("RH_EMAIL", "rh.env@stages.tn")
    monkeypatch.setenv("RH_PASSWORD", "secret123")
    AuthService()
    AuthService()  # second démarrage : ne doit pas lever de 409
    assert UserRepository().get_by_email("rh.env@stages.tn")["role"] == "RH"

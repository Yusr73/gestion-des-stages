from fastapi.testclient import TestClient

from app.main import app
from app.services.health_service import HealthService
from app.repositories.health_repository import HealthRepository
from app.routes.candidatures import candidature_service
from tests.helpers import auth_headers

client = TestClient(app)
# Sprint 2 (US02) : les routes RH exigent désormais un jeton
client.headers.update(auth_headers(client, "rh.main@stages.tn", "RH"))


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "message": "Bienvenue sur l'API Gestion des stages"
    }


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_service():
    assert HealthService().check_health() == {"status": "ok"}


def test_health_repository():
    assert HealthRepository().get_status() == {"status": "ok"}


def test_consulter_candidature_changes_status():
    response = client.get("/candidatures/1")
    assert response.status_code == 200
    assert response.json()["statut"] == "En cours"


def test_consulter_accepted_candidature_keeps_status():
    response = client.get("/candidatures/2")
    assert response.status_code == 200
    assert response.json()["statut"] == "Accept\u00e9e"


def test_consulter_rejected_candidature_keeps_status():
    response = client.get("/candidatures/3")
    assert response.status_code == 200
    assert response.json()["statut"] == "Refus\u00e9e"


def test_consulter_unknown_candidature():
    assert client.get("/candidatures/999").status_code == 404


def test_accepter_candidature_and_notify_student():
    response = client.post("/candidatures/4/accepter")

    assert response.status_code == 200
    assert response.json()["statut"] == "Accept\u00e9e"
    assert candidature_service.notification_service.notifications[-1]["etudiant"] == "Etudiant 4"


def test_accepter_already_decided_candidature():
    assert client.post("/candidatures/2/accepter").status_code == 409


def test_accepter_rejected_candidature():
    assert client.post("/candidatures/3/accepter").status_code == 409


def test_accepter_unknown_candidature():
    assert client.post("/candidatures/999/accepter").status_code == 404


def test_refuser_candidature_and_notify_student():
    response = client.post("/candidatures/5/refuser")

    assert response.status_code == 200
    assert response.json()["statut"] == "Refus\u00e9e"
    assert candidature_service.notification_service.notifications[-1]["etudiant"] == "Etudiant 5"


def test_refuser_already_accepted_candidature():
    assert client.post("/candidatures/2/refuser").status_code == 409


def test_refuser_already_rejected_candidature():
    assert client.post("/candidatures/3/refuser").status_code == 409


def test_refuser_unknown_candidature():
    assert client.post("/candidatures/999/refuser").status_code == 404

from app.services.notification_service import NotificationService


def test_notification_retries_and_succeeds(monkeypatch):
    service = NotificationService()
    attempts = []

    def fake_send_email(recipient, message):
        attempts.append(recipient)
        if len(attempts) < 2:
            raise RuntimeError("Temporary SMTP error")

    monkeypatch.setattr(service, "_send_email", fake_send_email)

    result = service.notifier_acceptation({
        "id": 10,
        "etudiant": "Etudiant test",
        "email": "test@example.com"
    })

    assert len(attempts) == 2
    assert result["tentatives"] == 2
    assert result["statut_envoi"] == "Envoyee"


def test_notification_stops_after_three_failures(monkeypatch):
    service = NotificationService()
    attempts = []

    def fake_send_email(recipient, message):
        attempts.append(recipient)
        raise RuntimeError("SMTP unavailable")

    monkeypatch.setattr(service, "_send_email", fake_send_email)

    result = service.notifier_refus({
        "id": 11,
        "etudiant": "Etudiant test",
        "email": "test@example.com"
    })

    assert len(attempts) == 3
    assert result["tentatives"] == 3
    assert result["statut_envoi"] == "Echec"
    assert result["erreur"] == "SMTP unavailable"

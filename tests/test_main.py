from fastapi.testclient import TestClient

from app.main import app
from app.services.health_service import HealthService
from app.repositories.health_repository import HealthRepository

client = TestClient(app)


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
    service = HealthService()

    assert service.check_health() == {"status": "ok"}


def test_health_repository():
    repository = HealthRepository()

    assert repository.get_status() == {"status": "ok"}

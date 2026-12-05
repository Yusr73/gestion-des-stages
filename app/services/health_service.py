from app.repositories.health_repository import HealthRepository


class HealthService:
    """Handles health-check business logic."""

    def __init__(self):
        self.repository = HealthRepository()

    def check_health(self) -> dict:
        return self.repository.get_status()

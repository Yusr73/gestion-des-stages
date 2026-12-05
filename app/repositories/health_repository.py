class HealthRepository:
    """Provides access to application health information."""

    def get_status(self) -> dict:
        return {"status": "ok"}

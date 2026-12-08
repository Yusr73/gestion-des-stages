class AppError(Exception):
    """Erreur métier convertie en réponse HTTP (voir app/main.py)."""

    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail

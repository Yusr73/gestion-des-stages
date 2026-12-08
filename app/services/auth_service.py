import os

from dotenv import load_dotenv

from app.exceptions import AppError
from app.repositories.user_repository import UserRepository
from app.security import create_token, hash_password, verify_password

load_dotenv()


class AuthService:
    def __init__(self):
        self.repository = UserRepository()
        self._seed_rh()

    def _seed_rh(self):
        """Crée un compte RH au démarrage si RH_EMAIL / RH_PASSWORD sont définis."""
        email, password = os.getenv("RH_EMAIL"), os.getenv("RH_PASSWORD")
        if email and password and self.repository.get_by_email(email) is None:
            self.create_user(email, password, "RH")

    def create_user(self, email: str, password: str, role: str):
        if self.repository.get_by_email(email):
            raise AppError(409, "Un compte existe déjà avec cet e-mail")
        return self.repository.create(email, hash_password(password), role)

    def login(self, email: str, password: str) -> str:
        user = self.repository.get_by_email(email)
        if user is None or not verify_password(password, user["password_hash"]):
            raise AppError(401, "Identifiants invalides")
        return create_token(user["id"], user["role"])

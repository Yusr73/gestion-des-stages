from typing import Annotated

from pydantic import BaseModel, StringConstraints

NonEmpty = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

ROLES = ("ETUDIANT", "RH", "ENCADRANT")


class RegisterRequest(BaseModel):
    email: NonEmpty
    password: Annotated[str, StringConstraints(min_length=6)]


class LoginRequest(BaseModel):
    email: NonEmpty
    password: NonEmpty

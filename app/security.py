import base64
import hashlib
import hmac
import json
import os
import time

from dotenv import load_dotenv

load_dotenv()  # APP_SECRET doit être lu avant la ligne ci-dessous

SECRET = os.getenv("APP_SECRET", "dev-secret-change-me").encode()
TOKEN_TTL = 3600  # secondes


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)
    return salt.hex() + "$" + digest.hex()


def verify_password(password: str, stored: str) -> bool:
    salt_hex, digest_hex = stored.split("$")
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt_hex), 100_000
    )
    return hmac.compare_digest(digest.hex(), digest_hex)


def _sign(data: bytes) -> str:
    return hmac.new(SECRET, data, hashlib.sha256).hexdigest()


def create_token(user_id: int, role: str, ttl: int = TOKEN_TTL) -> str:
    payload = json.dumps(
        {"sub": user_id, "role": role, "exp": time.time() + ttl}
    ).encode()
    return base64.urlsafe_b64encode(payload).decode() + "." + _sign(payload)


def decode_token(token: str):
    try:
        body, signature = token.split(".")
        payload = base64.urlsafe_b64decode(body.encode())
        if not hmac.compare_digest(_sign(payload), signature):
            return None
        data = json.loads(payload)
        return data if data["exp"] >= time.time() else None
    except Exception:
        return None

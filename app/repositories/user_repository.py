from app.database import execute, fetch_one, init_db


class UserRepository:
    def __init__(self):
        init_db()

    def create(self, email, password_hash, role):
        user_id = execute(
            "INSERT INTO users (email, password_hash, role) VALUES (?, ?, ?)",
            (email, password_hash, role),
        )
        return self.get_by_id(user_id)

    def get_by_id(self, user_id):
        return fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))

    def get_by_email(self, email):
        return fetch_one("SELECT * FROM users WHERE email = ?", (email,))

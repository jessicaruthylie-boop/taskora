from pwdlib import PasswordHash
from sqlalchemy.dialects.postgresql import insert

from app.db import engine, settings
from app.models import User

POSITIONS = {
    "projectmanager@taskora.com": "Project Manager",
    "jessica@taskora.com": "Frontend Developer",
    "nia@taskora.com": "QA Engineer",
    "raka@taskora.com": "Backend Developer",
}

USERS = [
    ("Dina Pratama", "projectmanager@taskora.com"),
    ("Jessica", "jessica@taskora.com"),
    ("Raka Adi", "raka@taskora.com"),
    ("Nia Sari", "nia@taskora.com"),
]


def demo_secret(email: str):
    if email == "projectmanager@taskora.com":
        return settings.project_manager_password
    if email == "jessica@taskora.com" and settings.jessica_password:
        return settings.jessica_password
    return settings.demo_password


def seed():
    if not settings.demo_password or not settings.project_manager_password or settings.demo_password == settings.project_manager_password:
        raise SystemExit("Set distinct DEMO_PASSWORD and PROJECT_MANAGER_PASSWORD in backend/.env for local demo users.")
    hasher = PasswordHash.recommended()
    with engine.begin() as connection:
        for name, email in USERS:
            secret = demo_secret(email)
            connection.execute(
                insert(User).values(
                    name=name, email=email, position=POSITIONS.get(email),
                    role="project_manager" if email == "projectmanager@taskora.com" else "member",
                    password_hash=hasher.hash(secret.get_secret_value()),
                ).on_conflict_do_nothing(index_elements=["email"])
            )


if __name__ == "__main__":
    seed()

"""Provision a new local development database from an interactive terminal."""

from getpass import getpass
from pathlib import Path
from secrets import token_urlsafe

import psycopg
from psycopg import sql


def main():
    env = Path(__file__).with_name(".env")
    if env.exists():
        raise SystemExit("Existing .env found. No changes made.")
    password = token_urlsafe(32)
    with psycopg.connect(
        host="127.0.0.1", port=5432, dbname="postgres", user="postgres",
        password=getpass("Local PostgreSQL password for postgres: "),
        autocommit=True, connect_timeout=5,
    ) as admin:
        if admin.execute(
            "SELECT 1 FROM pg_database WHERE datname='taskora' "
            "UNION ALL SELECT 1 FROM pg_roles WHERE rolname='taskora_app'"
        ).fetchone():
            raise SystemExit("Existing database or role found. No changes made.")
        admin.execute(sql.SQL("CREATE ROLE taskora_app LOGIN PASSWORD {}").format(
            sql.Literal(password)
        ))
        with env.open("x", encoding="utf-8") as file:
            file.write(
                f"DATABASE_URL=postgresql+psycopg://taskora_app:{password}@127.0.0.1:5432/taskora\n"
                f"PROJECT_MANAGER_PASSWORD={token_urlsafe(24)}\n"
                f"DEMO_PASSWORD={token_urlsafe(16)}\n"
                f"JWT_SECRET={token_urlsafe(48)}\n"
            )
        admin.execute("CREATE DATABASE taskora OWNER taskora_app")
    print("Taskora database ready. Local credentials are in backend/.env.")


if __name__ == "__main__":
    main()

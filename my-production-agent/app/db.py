from __future__ import annotations

import uuid

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from .auth import hash_password, normalize_user_id, verify_password
from .config import settings


def create_pool() -> ConnectionPool:
    return ConnectionPool(
        conninfo=settings.database_url,
        min_size=1,
        max_size=5,
        kwargs={"row_factory": dict_row},
        open=False,
    )


def init_db(pool: ConnectionPool) -> None:
    pool.open()
    with pool.connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                is_active BOOLEAN NOT NULL DEFAULT TRUE,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        )


def seed_default_user(pool: ConnectionPool) -> None:
    username = normalize_user_id(settings.seed_admin_username)
    password_hash = hash_password(settings.seed_admin_password)
    with pool.connection() as conn:
        conn.execute(
            """
            INSERT INTO users (id, username, password_hash, is_active)
            VALUES (%s, %s, %s, TRUE)
            ON CONFLICT (username) DO NOTHING
            """,
            (str(uuid.uuid4()), username, password_hash),
        )


def create_user(pool: ConnectionPool, username: str, password: str) -> dict:
    user = {
        "id": str(uuid.uuid4()),
        "username": normalize_user_id(username),
        "password_hash": hash_password(password),
    }
    try:
        with pool.connection() as conn:
            row = conn.execute(
                """
                INSERT INTO users (id, username, password_hash, is_active)
                VALUES (%(id)s, %(username)s, %(password_hash)s, TRUE)
                RETURNING id, username, is_active
                """,
                user,
            ).fetchone()
    except psycopg.errors.UniqueViolation as exc:
        raise ValueError("Username already exists") from exc

    return dict(row)


def authenticate_user(pool: ConnectionPool, username: str, password: str) -> dict | None:
    normalized_username = normalize_user_id(username)
    with pool.connection() as conn:
        row = conn.execute(
            """
            SELECT id, username, password_hash, is_active
            FROM users
            WHERE username = %s
            """,
            (normalized_username,),
        ).fetchone()

    if not row or not row["is_active"]:
        return None
    if not verify_password(password, row["password_hash"]):
        return None

    return {
        "id": row["id"],
        "username": row["username"],
        "is_active": row["is_active"],
    }


def ping_db(pool: ConnectionPool) -> None:
    with pool.connection() as conn:
        conn.execute("SELECT 1")

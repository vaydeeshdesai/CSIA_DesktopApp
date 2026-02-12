from __future__ import annotations

from typing import Any

from app.database.connection import get_connection


Row = dict[str, Any]


class UserRepository:
    def create_user(self, email: str, password_hash: str, created_at: str) -> int:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO users (email, password_hash, created_at) VALUES (?, ?, ?)",
                (email, password_hash, created_at),
            )
            last_id = cur.lastrowid
            if last_id is None:
                raise RuntimeError("Failed to create user.")
            return int(last_id)

    def get_by_email(self, email: str) -> Row | None:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE email = ?", (email,))
            row = cur.fetchone()
            return dict(row) if row else None

    def update_password(self, email: str, password_hash: str) -> None:
        with get_connection() as conn:
            conn.execute(
                "UPDATE users SET password_hash = ? WHERE email = ?",
                (password_hash, email),
            )

    # Login attempts
    def get_login_attempt(self, email: str) -> Row | None:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM login_attempts WHERE email = ?", (email,))
            row = cur.fetchone()
            return dict(row) if row else None

    def upsert_login_attempt(self, email: str, attempts: int, last_attempt_at: str, locked_until: str | None) -> None:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT id FROM login_attempts WHERE email = ?", (email,))
            row = cur.fetchone()
            if row:
                conn.execute(
                    """
                    UPDATE login_attempts
                    SET attempts = ?, last_attempt_at = ?, locked_until = ?
                    WHERE email = ?
                    """,
                    (attempts, last_attempt_at, locked_until, email),
                )
            else:
                conn.execute(
                    """
                    INSERT INTO login_attempts (email, attempts, last_attempt_at, locked_until)
                    VALUES (?, ?, ?, ?)
                    """,
                    (email, attempts, last_attempt_at, locked_until),
                )

    def reset_login_attempts(self, email: str) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM login_attempts WHERE email = ?", (email,))

    # Password reset
    def create_reset_code(self, email: str, code: str, expires_at: str) -> None:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO password_resets (email, reset_code, expires_at, used)
                VALUES (?, ?, ?, 0)
                """,
                (email, code, expires_at),
            )

    def get_valid_reset_code(self, email: str, code: str) -> Row | None:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT * FROM password_resets
                WHERE email = ? AND reset_code = ? AND used = 0
                ORDER BY id DESC
                LIMIT 1
                """,
                (email, code),
            )
            row = cur.fetchone()
            if not row:
                return None
            return dict(row)

    def mark_reset_used(self, reset_id: int) -> None:
        with get_connection() as conn:
            conn.execute(
                "UPDATE password_resets SET used = 1 WHERE id = ?",
                (reset_id,),
            )

    def cleanup_expired_resets(self, now_str: str) -> None:
        with get_connection() as conn:
            conn.execute(
                "DELETE FROM password_resets WHERE expires_at < ?",
                (now_str,),
            )

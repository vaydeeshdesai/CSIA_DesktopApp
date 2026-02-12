from __future__ import annotations

import secrets
from datetime import datetime, timedelta
from typing import Any

from app.config import DATETIME_FORMAT
from app.repositories.user_repo import UserRepository
from app.services.security import hash_password, verify_password


Row = dict[str, Any]


class AuthService:
    MAX_ATTEMPTS = 5
    ATTEMPT_WINDOW_MINUTES = 10
    LOCKOUT_MINUTES = 10
    RESET_EXPIRY_MINUTES = 15

    def __init__(self) -> None:
        self._repo = UserRepository()
        self.current_user: Row | None = None

    def register(self, email: str, password: str) -> tuple[bool, str]:
        if not email or not password:
            return False, "Email and password are required."
        if self._repo.get_by_email(email):
            return False, "Email is already registered."
        password_hash = hash_password(password)
        created_at = datetime.now().strftime(DATETIME_FORMAT)
        self._repo.create_user(email, password_hash, created_at)
        return True, "Registration successful."

    def login(self, email: str, password: str) -> tuple[bool, str]:
        now = datetime.now()
        attempt = self._repo.get_login_attempt(email)
        if attempt and attempt.get("locked_until"):
            locked_until = datetime.strptime(attempt["locked_until"], DATETIME_FORMAT)
            if locked_until > now:
                return False, f"Account locked until {locked_until.strftime(DATETIME_FORMAT)}."

        user = self._repo.get_by_email(email)
        if not user or not verify_password(password, user["password_hash"]):
            self._record_failed_attempt(email, now, attempt)
            return False, "Invalid email or password."

        self._repo.reset_login_attempts(email)
        self.current_user = user
        return True, "Login successful."

    def logout(self) -> None:
        self.current_user = None

    def _record_failed_attempt(self, email: str, now: datetime, attempt: Row | None) -> None:
        now_str = now.strftime(DATETIME_FORMAT)
        attempts = 1
        locked_until = None
        if attempt:
            last_attempt = datetime.strptime(attempt["last_attempt_at"], DATETIME_FORMAT)
            if now - last_attempt <= timedelta(minutes=self.ATTEMPT_WINDOW_MINUTES):
                attempts = attempt["attempts"] + 1
            else:
                attempts = 1
        if attempts >= self.MAX_ATTEMPTS:
            locked_until = (now + timedelta(minutes=self.LOCKOUT_MINUTES)).strftime(DATETIME_FORMAT)
        self._repo.upsert_login_attempt(email, attempts, now_str, locked_until)

    def generate_reset_code(self, email: str) -> tuple[bool, str]:
        if not email:
            return False, "Email is required."
        user = self._repo.get_by_email(email)
        if not user:
            return False, "Email not found."

        code = f"{secrets.randbelow(900000) + 100000}"
        expires_at = (datetime.now() + timedelta(minutes=self.RESET_EXPIRY_MINUTES)).strftime(DATETIME_FORMAT)
        now_str = datetime.now().strftime(DATETIME_FORMAT)
        self._repo.cleanup_expired_resets(now_str)
        self._repo.create_reset_code(email, code, expires_at)
        return True, code

    def confirm_reset_code(self, email: str, code: str, new_password: str) -> tuple[bool, str]:
        if not (email and code and new_password):
            return False, "All fields are required."
        record = self._repo.get_valid_reset_code(email, code)
        if not record:
            return False, "Invalid reset code."
        expires_at = datetime.strptime(record["expires_at"], DATETIME_FORMAT)
        if expires_at < datetime.now():
            return False, "Reset code has expired."
        password_hash = hash_password(new_password)
        self._repo.update_password(email, password_hash)
        self._repo.mark_reset_used(record["id"])
        return True, "Password reset successful."

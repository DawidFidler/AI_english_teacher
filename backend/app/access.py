"""Passcode check and access tokens (data-model.md AccessGuard).

Everything lives in memory: one user, one server instance (research R7).
"""

import hmac
import math
import secrets
import time
from collections.abc import Callable
from dataclasses import dataclass

from app import config


@dataclass
class UnlockResult:
    ok: bool
    access_token: str | None = None
    attempts_left: int | None = None  # after a wrong passcode
    locked: bool = False
    retry_after_seconds: int | None = None  # while locked


class AccessGuard:
    def __init__(
        self,
        passcode: str,
        clock: Callable[[], float] = time.monotonic,
        token_ttl_seconds: int = config.ACCESS_TOKEN_TTL_SECONDS,
        max_attempts: int = config.MAX_ATTEMPTS,
        lockout_seconds: int = config.LOCKOUT_SECONDS,
    ) -> None:
        self._passcode = passcode
        self._clock = clock
        self._token_ttl = token_ttl_seconds
        self._max_attempts = max_attempts
        self._lockout_seconds = lockout_seconds
        self.access_tokens: dict[str, float] = {}  # token -> expiry time
        self.failed_attempts = 0
        self.locked_until: float | None = None

    def unlock(self, attempt: str) -> UnlockResult:
        """Check a passcode attempt; on success issue a new access token (FR-017 lock-out)."""
        now = self._clock()
        if self.locked_until is not None:
            if now < self.locked_until:
                # Locked: refuse every attempt, even a correct one, without checking it.
                return UnlockResult(
                    ok=False, locked=True, retry_after_seconds=math.ceil(self.locked_until - now)
                )
            self.locked_until = None  # the lock has expired
            self.failed_attempts = 0

        if not self._passcode_matches(attempt):
            self.failed_attempts += 1
            if self.failed_attempts >= self._max_attempts:
                self.locked_until = now + self._lockout_seconds
                return UnlockResult(
                    ok=False, locked=True, retry_after_seconds=self._lockout_seconds
                )
            return UnlockResult(ok=False, attempts_left=self._max_attempts - self.failed_attempts)

        self.failed_attempts = 0
        token = secrets.token_urlsafe(32)
        self.access_tokens[token] = self._clock() + self._token_ttl
        return UnlockResult(ok=True, access_token=token)

    def is_valid(self, token: str) -> bool:
        """True if the access token exists and has not expired. Expired tokens are dropped."""
        expiry = self.access_tokens.get(token)
        if expiry is None:
            return False
        if self._clock() >= expiry:
            del self.access_tokens[token]
            return False
        return True

    def _passcode_matches(self, attempt: str) -> bool:
        # compare_digest takes the same time for any input, so timing does not leak the passcode.
        return hmac.compare_digest(attempt.encode("utf-8"), self._passcode.encode("utf-8"))

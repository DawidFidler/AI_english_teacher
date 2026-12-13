"""All tunable values in one place (see plan.md "Central configuration").

Change numbers and model IDs here, not in the code that uses them.
Secrets come only from environment variables (Constitution IV).
"""

import os

# --- Conversation session (FR-007, research R5; lengths: feature 004 research R6) ---
SESSION_LENGTHS_SECONDS = (180, 300, 600)  # 3, 5 and 10 minutes to choose from
SESSION_SECONDS = 300  # default length: 5 minutes (selected every time)
WRAP_UP_LEAD_SECONDS = 20  # ask the partner to say goodbye 20 s before the end
HARD_STOP_GRACE_SECONDS = 30  # close the session no matter what 30 s after the end


def session_timing(seconds: int) -> dict:
    """Timing of one session length (feature 004 data-model.md SessionLength)."""
    return {
        "seconds": seconds,
        "wrap_up_at_seconds": seconds - WRAP_UP_LEAD_SECONDS,
        "hard_stop_seconds": seconds + HARD_STOP_GRACE_SECONDS,
    }


WRAP_UP_AT_SECONDS = session_timing(SESSION_SECONDS)["wrap_up_at_seconds"]  # 4:40 for 5 minutes
HARD_STOP_SECONDS = session_timing(SESSION_SECONDS)["hard_stop_seconds"]  # 5:30 for 5 minutes

# --- Passcode and access (FR-014, FR-017, research R7) ---
MAX_ATTEMPTS = 5  # wrong passcodes in a row before the lock-out
LOCKOUT_SECONDS = 300  # lock-out length: 5 minutes
ACCESS_TOKEN_TTL_SECONDS = 3600  # how long one unlock is valid

# --- Gemini models (research R1, R6) ---
LIVE_MODEL = "gemini-4-live"
LIVE_VOICE = "Orus"  # Fidgy's male voice, chosen by the owner by ear (feature 002, research R1)
# The JS SDK supports ephemeral tokens on v1alpha only; switch here if Google changes it.
LIVE_API_VERSION = "v1alpha"
LIVE_TOKEN_SESSION_START_SECONDS = 60  # time to open the Live session with a new token
LIVE_TOKEN_EXPIRE_SECONDS = 1800  # how long the opened session may run
FEEDBACK_MODEL = "gemini-3.5-flash-lite"

# --- Turn-taking (FR-018 to FR-020, research R12) ---
TALK_MODES = ("auto", "button")  # first one is the default
AUTO_SILENCE_MS = 2000  # auto mode: silence before the partner replies

# --- Feedback request limits (contracts/api.md) ---
MAX_AUDIO_BYTES = 15 * 1024 * 1024
MAX_TURNS = 500
MIN_USER_WORDS = 15  # below this the user "said too little" to analyse


class MissingSecretError(RuntimeError):
    """Raised at startup when a required environment variable is not set."""


def read_secret(name: str) -> str:
    """Return a required secret from the environment or fail with a clear message."""
    value = os.environ.get(name, "").strip()
    if not value:
        raise MissingSecretError(
            f"Environment variable {name} is not set. "
            "Copy .env.example to .env and fill it in (see quickstart.md)."
        )
    return value

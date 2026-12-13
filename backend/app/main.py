"""FastAPI app: API endpoints from contracts/api.md and the static frontend."""

import base64
import binascii
import logging
import random
from collections.abc import Callable
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app import config, topics
from app.access import AccessGuard
from app.gemini import (
    GeminiUnavailableError,
    analyse_feedback,
    create_live_token,
    feedback_generator,
    not_enough_speech_report,
)

logger = logging.getLogger("uvicorn.error")  # shows up in the server log (and on Render)

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"


class FrontendFiles(StaticFiles):
    """Static frontend that browsers re-check on every load (ETag), so a new version is never
    replaced by a stale cached copy (feature 002: an old cached audio.js kept Fidgy's mouth still)."""

    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        response.headers["Cache-Control"] = "no-cache"
        return response


class ApiError(HTTPException):
    """HTTP error with the contract's body format: {"error": ..., "message": ...}."""

    def __init__(self, status_code: int, error: str, message: str, **extra) -> None:
        super().__init__(status_code=status_code)
        self.body = {"error": error, "message": message, **extra}


class UnlockRequest(BaseModel):
    passcode: str


class LiveTokenRequest(BaseModel):
    talk_mode: Literal["auto", "button"] = "auto"  # must match config.TALK_MODES
    topic_id: str = Field(default=topics.DEFAULT_TOPIC_ID, max_length=64)  # feature 004
    session_seconds: int = config.SESSION_SECONDS  # one of config.SESSION_LENGTHS_SECONDS


class TurnIn(BaseModel):
    speaker: Literal["user", "partner"]
    text: str


class FeedbackRequest(BaseModel):
    turns: list[TurnIn] = Field(default_factory=list, max_length=config.MAX_TURNS)
    audio_wav_base64: str | None = None


def count_user_words(turns: list[TurnIn]) -> int:
    return sum(len(t.text.split()) for t in turns if t.speaker == "user")


def decode_audio(audio_wav_base64: str | None) -> bytes | None:
    """Decode the user's WAV; 413 if too large, 422 if not valid base64 (contracts/api.md)."""
    if not audio_wav_base64:
        return None
    # Cheap size check before decoding: 4 base64 characters carry 3 bytes.
    if len(audio_wav_base64) * 3 // 4 > config.MAX_AUDIO_BYTES:
        raise ApiError(413, "audio_too_large", "The recording is too large to analyse.")
    try:
        audio = base64.b64decode(audio_wav_base64, validate=True)
    except (binascii.Error, ValueError):
        raise ApiError(422, "invalid_audio", "The recording could not be read.")
    if len(audio) > config.MAX_AUDIO_BYTES:
        raise ApiError(413, "audio_too_large", "The recording is too large to analyse.")
    return audio


def create_app(
    guard: AccessGuard | None = None,
    live_token_creator: Callable[[str, str], dict] | None = None,
    feedback_generate: Callable[[list], str] | None = None,
    rng: random.Random | None = None,
) -> FastAPI:
    """Build the app. Tests pass fakes; production reads secrets from the environment."""
    if guard is None:
        guard = AccessGuard(passcode=config.read_secret("APP_PASSCODE"))
    if live_token_creator is None:
        api_key = config.read_secret("GEMINI_API_KEY")

        def live_token_creator(talk_mode: str, system_instruction: str) -> dict:
            return create_live_token(api_key, talk_mode, system_instruction)

    if feedback_generate is None:
        feedback_generate = feedback_generator(config.read_secret("GEMINI_API_KEY"))

    if rng is None:
        rng = random.Random()  # free-chat angle and "Surprise me" (feature 004, research R3)

    app = FastAPI(title="AI English Teacher")
    app.state.guard = guard

    @app.exception_handler(ApiError)
    async def api_error_handler(_: Request, exc: ApiError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content=exc.body, headers=exc.headers)

    def require_access(authorization: str = Header(default="")) -> str:
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer" or not guard.is_valid(token.strip()):
            raise ApiError(401, "unauthorized", "Please enter the passcode again.")
        return token

    @app.get("/healthz")
    def healthz() -> dict:
        return {"status": "ok"}

    @app.post("/api/unlock")
    def unlock(body: UnlockRequest) -> dict:
        result = guard.unlock(body.passcode)
        if result.locked:
            minutes = max(1, -(-result.retry_after_seconds // 60))  # round up
            error = ApiError(
                429,
                "locked",
                f"Too many wrong attempts. Please try again in {minutes} minute"
                f"{'s' if minutes > 1 else ''}.",
                retry_after_seconds=result.retry_after_seconds,
            )
            error.headers = {"Retry-After": str(result.retry_after_seconds)}
            raise error
        if not result.ok:
            raise ApiError(
                401,
                "wrong_passcode",
                "Wrong passcode. Please try again.",
                attempts_left=result.attempts_left,
            )
        return {
            "access_token": result.access_token,
            "expires_in": config.ACCESS_TOKEN_TTL_SECONDS,
            "session_seconds": config.SESSION_SECONDS,
            "wrap_up_at_seconds": config.WRAP_UP_AT_SECONDS,
            "hard_stop_seconds": config.HARD_STOP_SECONDS,
            "default_topic_id": topics.DEFAULT_TOPIC_ID,  # feature 004
            "session_lengths": [config.session_timing(s) for s in config.SESSION_LENGTHS_SECONDS],
            "topics": topics.catalogue(),
        }

    @app.post("/api/live-token")
    def live_token(
        body: LiveTokenRequest | None = None, _: str = Depends(require_access)
    ) -> dict:
        talk_mode = body.talk_mode if body else config.TALK_MODES[0]
        topic_id = body.topic_id if body else topics.DEFAULT_TOPIC_ID
        session_seconds = body.session_seconds if body else config.SESSION_SECONDS
        if session_seconds not in config.SESSION_LENGTHS_SECONDS:  # before any AI usage (FR-015)
            raise ApiError(422, "unknown_length", "This session length is not available.")
        if not topics.is_known(topic_id):  # checked before any AI usage (feature 004 FR-010)
            raise ApiError(
                422, "unknown_topic", "This topic is not available. Please choose another one."
            )
        resolved, surprise = topics.resolve_choice(topic_id, rng)
        instruction = topics.build_partner_instruction(resolved, surprise, session_seconds)
        try:
            result = live_token_creator(talk_mode, instruction)
        except GeminiUnavailableError as exc:
            logger.warning("Live token failed: %s", exc)
            raise ApiError(
                503,
                "service_unavailable",
                "Practice is unavailable right now (the free AI limit may be reached). "
                "Please try again later.",
            )
        return {**result, "topic": topics.public_topic(resolved), "session_seconds": session_seconds}

    @app.post("/api/feedback")
    def feedback(body: FeedbackRequest, _: str = Depends(require_access)) -> dict:
        audio = decode_audio(body.audio_wav_base64)
        if count_user_words(body.turns) < config.MIN_USER_WORDS:
            return not_enough_speech_report()  # nothing worth analysing - no Gemini call
        turns = [t.model_dump() for t in body.turns]
        try:
            return analyse_feedback(turns, audio, feedback_generate)
        except GeminiUnavailableError as exc:
            logger.warning("Feedback failed: %s", exc)
            raise ApiError(
                503,
                "service_unavailable",
                "Feedback is unavailable right now (the free AI limit may be reached). "
                "Your transcript is below.",
            )

    # Static frontend last, so it does not shadow the API routes.
    if FRONTEND_DIR.is_dir():
        app.mount("/", FrontendFiles(directory=FRONTEND_DIR, html=True), name="frontend")

    return app


# Run with: uvicorn app.main:create_app --factory --app-dir backend
# (--factory makes uvicorn call create_app(), so importing this module needs no secrets)

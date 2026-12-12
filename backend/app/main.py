"""FastAPI app: API endpoints from contracts/api.md and the static frontend."""

from collections.abc import Callable
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app import config
from app.access import AccessGuard
from app.gemini import GeminiUnavailableError, create_live_token

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"


class ApiError(HTTPException):
    """HTTP error with the contract's body format: {"error": ..., "message": ...}."""

    def __init__(self, status_code: int, error: str, message: str, **extra) -> None:
        super().__init__(status_code=status_code)
        self.body = {"error": error, "message": message, **extra}


class UnlockRequest(BaseModel):
    passcode: str


class LiveTokenRequest(BaseModel):
    talk_mode: Literal["auto", "button"] = "auto"  # must match config.TALK_MODES


def create_app(
    guard: AccessGuard | None = None,
    live_token_creator: Callable[[str], dict] | None = None,
) -> FastAPI:
    """Build the app. Tests pass fakes; production reads secrets from the environment."""
    if guard is None:
        guard = AccessGuard(passcode=config.read_secret("APP_PASSCODE"))
    if live_token_creator is None:
        api_key = config.read_secret("GEMINI_API_KEY")

        def live_token_creator(talk_mode: str) -> dict:
            return create_live_token(api_key, talk_mode)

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
        if not result.ok:
            raise ApiError(401, "wrong_passcode", "Wrong passcode. Please try again.")
        return {
            "access_token": result.access_token,
            "expires_in": config.ACCESS_TOKEN_TTL_SECONDS,
            "session_seconds": config.SESSION_SECONDS,
            "wrap_up_at_seconds": config.WRAP_UP_AT_SECONDS,
            "hard_stop_seconds": config.HARD_STOP_SECONDS,
        }

    @app.post("/api/live-token")
    def live_token(
        body: LiveTokenRequest | None = None, _: str = Depends(require_access)
    ) -> dict:
        talk_mode = body.talk_mode if body else config.TALK_MODES[0]
        try:
            return live_token_creator(talk_mode)
        except GeminiUnavailableError:
            raise ApiError(
                503,
                "service_unavailable",
                "Practice is unavailable right now (the free AI limit may be reached). "
                "Please try again later.",
            )

    # Static frontend last, so it does not shadow the API routes.
    if FRONTEND_DIR.is_dir():
        app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

    return app


# Run with: uvicorn app.main:create_app --factory --app-dir backend
# (--factory makes uvicorn call create_app(), so importing this module needs no secrets)

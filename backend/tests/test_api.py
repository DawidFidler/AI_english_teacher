from fastapi.testclient import TestClient

from app import config
from app.gemini import GeminiUnavailableError

from conftest import TEST_PASSCODE


def test_healthz(client: TestClient):
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_unlock_success_returns_token_and_timing(client: TestClient):
    response = client.post("/api/unlock", json={"passcode": TEST_PASSCODE})

    assert response.status_code == 200
    body = response.json()
    assert body["access_token"]
    assert body["expires_in"] == config.ACCESS_TOKEN_TTL_SECONDS
    assert body["session_seconds"] == config.SESSION_SECONDS
    assert body["wrap_up_at_seconds"] == config.WRAP_UP_AT_SECONDS
    assert body["hard_stop_seconds"] == config.HARD_STOP_SECONDS


def test_unlock_wrong_passcode_returns_401(client: TestClient):
    response = client.post("/api/unlock", json={"passcode": "wrong"})

    assert response.status_code == 401
    assert response.json()["error"] == "wrong_passcode"
    assert response.json()["message"]


def test_unlock_missing_body_returns_422(client: TestClient):
    response = client.post("/api/unlock", json={})

    assert response.status_code == 422


def test_frontend_is_served_at_root(client: TestClient):
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


# --- /api/live-token (User Story 1) ---


def test_live_token_returns_token(client: TestClient, auth_header: dict, live_tokens):
    response = client.post("/api/live-token", headers=auth_header)

    assert response.status_code == 200
    body = response.json()
    assert body["token"].startswith("auth_tokens/")
    assert body["model"]
    assert body["api_version"]
    assert body["expires_at"]
    assert live_tokens.calls == 1


def test_live_token_without_access_token_returns_401(client: TestClient, live_tokens):
    response = client.post("/api/live-token")

    assert response.status_code == 401
    assert response.json()["error"] == "unauthorized"
    assert live_tokens.calls == 0  # no AI usage without a valid passcode (FR-014)


def test_live_token_with_expired_access_token_returns_401(
    client: TestClient, auth_header: dict, clock
):
    clock.advance(config.ACCESS_TOKEN_TTL_SECONDS)

    response = client.post("/api/live-token", headers=auth_header)

    assert response.status_code == 401


def test_live_token_returns_503_when_gemini_refuses(
    client: TestClient, auth_header: dict, live_tokens
):
    live_tokens.fail_with = GeminiUnavailableError("quota exceeded")

    response = client.post("/api/live-token", headers=auth_header)

    assert response.status_code == 503
    assert response.json()["error"] == "service_unavailable"


# --- Talk modes (FR-018 to FR-020) ---


def test_live_token_default_talk_mode_is_auto(client: TestClient, auth_header: dict, live_tokens):
    response = client.post("/api/live-token", headers=auth_header)

    assert response.status_code == 200
    assert live_tokens.last_talk_mode == "auto"
    assert response.json()["talk_mode"] == "auto"


def test_live_token_button_talk_mode_is_passed_through(
    client: TestClient, auth_header: dict, live_tokens
):
    response = client.post("/api/live-token", headers=auth_header, json={"talk_mode": "button"})

    assert response.status_code == 200
    assert live_tokens.last_talk_mode == "button"


def test_live_token_invalid_talk_mode_returns_422(client: TestClient, auth_header: dict, live_tokens):
    response = client.post("/api/live-token", headers=auth_header, json={"talk_mode": "shout"})

    assert response.status_code == 422
    assert live_tokens.calls == 0


# --- Lock-out (FR-017, contracts/api.md) ---


def test_unlock_wrong_passcode_returns_attempts_left(client: TestClient):
    response = client.post("/api/unlock", json={"passcode": "wrong"})

    assert response.json()["attempts_left"] == config.MAX_ATTEMPTS - 1


def test_unlock_locked_returns_429_with_retry_after(client: TestClient, clock):
    for _ in range(config.MAX_ATTEMPTS):
        client.post("/api/unlock", json={"passcode": "wrong"})
    clock.advance(10)

    response = client.post("/api/unlock", json={"passcode": TEST_PASSCODE})

    assert response.status_code == 429
    body = response.json()
    assert body["error"] == "locked"
    assert body["retry_after_seconds"] == config.LOCKOUT_SECONDS - 10
    assert response.headers["Retry-After"] == str(config.LOCKOUT_SECONDS - 10)
    assert "5 minutes" in body["message"]


def test_frontend_files_are_revalidated_by_the_browser(client):
    # Without this a browser may keep an old app file after an update (feature 002).
    response = client.get("/audio.js")
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-cache"

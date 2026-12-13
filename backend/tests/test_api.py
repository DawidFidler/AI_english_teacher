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


# --- Topics and scenes (feature 004) ---


def test_unlock_returns_the_topic_catalogue(client: TestClient):
    body = client.post("/api/unlock", json={"passcode": TEST_PASSCODE}).json()

    assert body["default_topic_id"] == "free_chat"
    ids = [entry["id"] for entry in body["topics"]]
    assert "travel" in ids and "restaurant" in ids and "surprise" in ids


def test_live_token_default_topic_is_free_chat(client: TestClient, auth_header: dict, live_tokens):
    response = client.post("/api/live-token", headers=auth_header)

    assert response.status_code == 200
    assert response.json()["topic"]["id"] == "free_chat"
    assert response.json()["session_seconds"] == 300
    assert "free chat" in live_tokens.last_instruction


def test_live_token_puts_the_chosen_topic_into_the_instruction(
    client: TestClient, auth_header: dict, live_tokens
):
    response = client.post("/api/live-token", headers=auth_header, json={"topic_id": "travel"})

    assert response.status_code == 200
    assert response.json()["topic"]["name"] == "Travel"
    assert "Today's conversation topic: Travel." in live_tokens.last_instruction
    assert "Never correct mistakes" in live_tokens.last_instruction


def test_live_token_scene(client: TestClient, auth_header: dict, live_tokens):
    response = client.post("/api/live-token", headers=auth_header, json={"topic_id": "doctor"})

    assert response.json()["topic"]["name"] == "At the doctor's"
    assert response.json()["topic"]["group"] == "scene"
    assert "You play the doctor." in live_tokens.last_instruction


def test_live_token_surprise_returns_the_picked_entry(
    client: TestClient, auth_header: dict, live_tokens
):
    topic = client.post("/api/live-token", headers=auth_header, json={"topic_id": "surprise"}).json()["topic"]

    assert topic["group"] in {"topic", "scene"}
    assert topic["name"] in live_tokens.last_instruction
    assert "what you have chosen" in live_tokens.last_instruction


def test_live_token_unknown_topic_returns_422_without_ai_usage(
    client: TestClient, auth_header: dict, live_tokens
):
    response = client.post("/api/live-token", headers=auth_header, json={"topic_id": "pirates"})

    assert response.status_code == 422
    assert response.json()["error"] == "unknown_topic"
    assert live_tokens.calls == 0


# --- Session length (feature 004, User Story 5) ---


def test_unlock_returns_three_session_lengths(client: TestClient):
    lengths = client.post("/api/unlock", json={"passcode": TEST_PASSCODE}).json()["session_lengths"]

    assert [length["seconds"] for length in lengths] == [180, 300, 600]
    assert lengths[0] == {"seconds": 180, "wrap_up_at_seconds": 160, "hard_stop_seconds": 210}
    assert lengths[1]["wrap_up_at_seconds"] == config.WRAP_UP_AT_SECONDS == 280
    assert lengths[1]["hard_stop_seconds"] == config.HARD_STOP_SECONDS == 330


def test_live_token_with_a_chosen_length(client: TestClient, auth_header: dict, live_tokens):
    response = client.post("/api/live-token", headers=auth_header, json={"session_seconds": 180})

    assert response.status_code == 200
    assert response.json()["session_seconds"] == 180
    assert "This session lasts about 3 minutes." in live_tokens.last_instruction


def test_live_token_unknown_length_returns_422_without_ai_usage(
    client: TestClient, auth_header: dict, live_tokens
):
    response = client.post("/api/live-token", headers=auth_header, json={"session_seconds": 7200})

    assert response.status_code == 422
    assert response.json()["error"] == "unknown_length"
    assert live_tokens.calls == 0

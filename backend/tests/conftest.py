"""Shared test fixtures: a controllable clock and a test client with fakes."""

import pytest
from fastapi.testclient import TestClient

from app.access import AccessGuard
from app.main import create_app

TEST_PASSCODE = "test-passcode"


class FakeClock:
    """A clock the test can move forward, so time-based rules run instantly."""

    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class FakeLiveTokens:
    """Replaces the real Gemini call; records calls and can simulate a refusal."""

    def __init__(self) -> None:
        self.calls = 0
        self.last_talk_mode: str | None = None
        self.last_instruction: str | None = None
        self.fail_with: Exception | None = None

    def __call__(self, talk_mode: str, system_instruction: str) -> dict:
        self.calls += 1
        self.last_talk_mode = talk_mode
        self.last_instruction = system_instruction
        if self.fail_with is not None:
            raise self.fail_with
        return {
            "token": "auth_tokens/fake",
            "model": "gemini-4-live",
            "api_version": "v1alpha",
            "talk_mode": talk_mode,
            "expires_at": "2026-12-12T12:30:00Z",
            "nudge_message": "Continue.",
        }


class FakeFeedbackModel:
    """Replaces the real feedback model call; returns prepared texts in order."""

    def __init__(self) -> None:
        self.responses: list[str] = []
        self.calls: list[list] = []
        self.fail_with: Exception | None = None

    def __call__(self, contents: list) -> str:
        self.calls.append(contents)
        if self.fail_with is not None:
            raise self.fail_with
        return self.responses.pop(0)


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def guard(clock: FakeClock) -> AccessGuard:
    return AccessGuard(passcode=TEST_PASSCODE, clock=clock)


@pytest.fixture
def live_tokens() -> FakeLiveTokens:
    return FakeLiveTokens()


@pytest.fixture
def feedback_model() -> FakeFeedbackModel:
    return FakeFeedbackModel()


@pytest.fixture
def client(
    guard: AccessGuard, live_tokens: FakeLiveTokens, feedback_model: FakeFeedbackModel
) -> TestClient:
    return TestClient(
        create_app(guard=guard, live_token_creator=live_tokens, feedback_generate=feedback_model)
    )


@pytest.fixture
def auth_header(client: TestClient) -> dict:
    response = client.post("/api/unlock", json={"passcode": TEST_PASSCODE})
    return {"Authorization": f"Bearer {response.json()['access_token']}"}

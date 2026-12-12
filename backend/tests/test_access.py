from app import config
from app.access import AccessGuard

from conftest import TEST_PASSCODE, FakeClock


def test_correct_passcode_issues_token(guard: AccessGuard):
    result = guard.unlock(TEST_PASSCODE)

    assert result.ok
    assert result.access_token
    assert guard.is_valid(result.access_token)


def test_wrong_passcode_is_rejected(guard: AccessGuard):
    result = guard.unlock("wrong")

    assert not result.ok
    assert result.access_token is None


def test_each_unlock_gets_a_new_token(guard: AccessGuard):
    first = guard.unlock(TEST_PASSCODE).access_token
    second = guard.unlock(TEST_PASSCODE).access_token

    assert first != second


def test_token_expires_after_ttl(guard: AccessGuard, clock: FakeClock):
    token = guard.unlock(TEST_PASSCODE).access_token

    clock.advance(config.ACCESS_TOKEN_TTL_SECONDS - 1)
    assert guard.is_valid(token)

    clock.advance(1)
    assert not guard.is_valid(token)
    assert token not in guard.access_tokens


def test_unknown_token_is_rejected(guard: AccessGuard):
    assert not guard.is_valid("not-a-real-token")

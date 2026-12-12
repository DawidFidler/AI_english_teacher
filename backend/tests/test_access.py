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


# --- Lock-out (FR-017, data-model.md AccessGuard) ---


def fail(guard: AccessGuard, times: int):
    return [guard.unlock("wrong") for _ in range(times)]


def test_attempts_left_counts_down(guard: AccessGuard):
    results = fail(guard, config.MAX_ATTEMPTS - 1)

    assert [r.attempts_left for r in results] == list(range(config.MAX_ATTEMPTS - 1, 0, -1))
    assert not any(r.locked for r in results)


def test_locks_after_max_attempts(guard: AccessGuard):
    last = fail(guard, config.MAX_ATTEMPTS)[-1]

    assert last.locked
    assert last.retry_after_seconds == config.LOCKOUT_SECONDS


def test_correct_passcode_is_refused_while_locked(guard: AccessGuard, clock: FakeClock):
    fail(guard, config.MAX_ATTEMPTS)
    clock.advance(config.LOCKOUT_SECONDS - 60)

    result = guard.unlock(TEST_PASSCODE)

    assert not result.ok
    assert result.locked
    assert result.retry_after_seconds == 60


def test_unlocks_after_lockout_expires(guard: AccessGuard, clock: FakeClock):
    fail(guard, config.MAX_ATTEMPTS)
    clock.advance(config.LOCKOUT_SECONDS)

    assert guard.unlock(TEST_PASSCODE).ok


def test_counter_restarts_after_lockout_expires(guard: AccessGuard, clock: FakeClock):
    fail(guard, config.MAX_ATTEMPTS)
    clock.advance(config.LOCKOUT_SECONDS)

    result = guard.unlock("wrong")

    assert result.attempts_left == config.MAX_ATTEMPTS - 1


def test_correct_passcode_resets_the_counter(guard: AccessGuard):
    fail(guard, config.MAX_ATTEMPTS - 1)
    guard.unlock(TEST_PASSCODE)

    result = guard.unlock("wrong")

    assert result.attempts_left == config.MAX_ATTEMPTS - 1

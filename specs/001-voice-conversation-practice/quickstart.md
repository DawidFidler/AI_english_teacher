# Quickstart: Run and Validate (Feature 001)

**Feature**: [spec.md](./spec.md) | **API**: [contracts/api.md](./contracts/api.md)

## Prerequisites

- Python 3.12+ and uv (see `docs/learning/01-setup.md`)
- A Gemini API key from Google AI Studio (free tier)
- Chrome or Edge on Windows; an iPhone with Safari for the mobile check

## 1. Configure secrets

Copy `.env.example` to `.env` in the repository root and fill in:

```text
GEMINI_API_KEY=<your key>
APP_PASSCODE=<your passcode>
```

`.env` is gitignored - never commit it.

## 2. Install and run locally

```powershell
uv venv --python (Get-Command python).Source
uv pip install -r backend/requirements-dev.txt
uv run --env-file .env python -m uvicorn app.main:create_app --factory --app-dir backend --reload
```

Use `python -m uvicorn` / `python -m pytest` (not the `uvicorn.exe` / `pytest.exe` launchers):
Windows Smart App Control blocks those unsigned launchers, the signed Python works.

On this machine add `--system-certs` to the two `uv` commands if you see a certificate error
(see docs/learning/01-setup.md).

Open `http://localhost:8000` in Chrome/Edge (localhost is allowed to use the microphone).

## 3. Automated tests

```powershell
uv run python -m pytest
```

Expected: all tests pass (passcode, lock-out, access tokens, API status codes, feedback parsing).

## 4. Manual acceptance (desktop)

Walk through the Gherkin scenarios in [spec.md](./spec.md):

| Story | Quick check |
|-------|-------------|
| US3 passcode | wrong code → error; right code → start screen; reload → prompt again; 5 wrong → locked |
| US1 conversation | Start → greeting within 5 s; talk; timer visible; End works; at 5:00 polite goodbye |
| US2 feedback | say "I go to cinema yesterday" → appears corrected with EN + PL explanation; transcript shown |
| Edge cases | deny microphone → clear message; turn Wi-Fi off mid-session → session ends, message shown |

## 5. First iPhone test (do this early)

Microphone access needs HTTPS, so test the deployed version:

1. Deploy to Render (step 6).
2. Open the Render URL in Safari, unlock, tap Start.
3. Check: partner is audible, partner does not hear itself (echo), the user is understood,
   the session reaches the feedback screen.

## 6. Deploy (Render free web service)

- New Web Service from the GitHub repo.
- Build: `pip install -r backend/requirements.txt`
- Start: `uvicorn app.main:create_app --factory --app-dir backend --host 0.0.0.0 --port $PORT`
- Environment: `GEMINI_API_KEY`, `APP_PASSCODE`, `PYTHON_VERSION=3.13`
- The first request after inactivity may take up to about a minute (free tier sleeps).

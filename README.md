# AI English Teacher

A personal web app for daily English speaking practice, used mainly on an iPhone.

An AI conversation partner, Fidgy - an animated character with a male voice - starts and leads a
spoken English conversation of 3, 5 or 10 minutes (level B1): free chat, a chosen topic, a role-play scene
(restaurant, doctor, job interview...) or a surprise. After the conversation you see your mistakes with corrections,
pronunciation notes and tips, in simple English with a Polish translation, plus the transcript.

Single user, non-commercial, runs on free tiers (Gemini API + Render).

## How it works

- `backend/` - Python (FastAPI). Checks the passcode, keeps the Gemini API key secret, gives the
  browser a short-lived one-use token for Gemini Live, and analyses the conversation for feedback.
  Topics and role-play scenes are in `backend/app/topics.py`.
- `frontend/` - plain HTML/CSS/JavaScript. Microphone, voice conversation, Fidgy's avatar
  (`avatar.js`, frames in `img/fidgy/`), colours in `theme.css`, feedback screen.
- `specs/` - the specifications, plans and tasks (built with
  [GitHub Spec Kit](https://github.com/github/spec-kit), spec-driven development).

## Run locally

See [quickstart.md](specs/001-voice-conversation-practice/quickstart.md). In short:

1. Copy `.env.example` to `.env` and fill in the two values below.
2. `uv run --env-file .env python -m uvicorn app.main:create_app --factory --app-dir backend --reload`
3. Open http://localhost:8000
4. Tests: `uv run python -m pytest`

## Environment variables

| Name | Meaning |
|------|---------|
| `GEMINI_API_KEY` | API key from Google AI Studio |
| `APP_PASSCODE` | the passcode you type to open the app |

Never commit them: `.env` is gitignored. On Render they are set in the service's Environment
settings.

## Deployment

Render free web service, auto-deployed on every push to `main`. Settings are in
[quickstart.md](specs/001-voice-conversation-practice/quickstart.md) (section 6).

## Install on the iPhone

The app can be added to the iPhone home screen and opened like a normal app (feature 003).
See [docs/install-on-iphone.md](docs/install-on-iphone.md).

## Learning notes

How this project was built step by step with Spec Kit: [docs/learning](docs/learning/README.md).
Ideas for later are kept in a local `docs/backlog.md` (not in git).

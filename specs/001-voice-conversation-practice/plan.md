# Implementation Plan: Daily Voice Conversation Practice (MVP)

**Branch**: `001-voice-conversation-practice` (work happens on `main`) | **Date**: 2026-12-12 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

A single-page web app where the user unlocks with a passcode, taps Start and talks for 5 minutes
with an AI partner, then sees feedback on mistakes and pronunciation. The browser talks to the
**Gemini Live API** (`gemini-4-live`, free tier) directly for real-time speech-to-speech, using a
one-use **ephemeral token** from a small **FastAPI** backend, so the API key never reaches the
browser. After the session the backend sends the transcript and the user's recorded audio to a
**Gemini Flash** model that returns structured JSON feedback (English + Polish). The backend
also serves the static HTML/CSS/JS frontend and is hosted for free on **Render** (HTTPS).

## Technical Context

**Language/Version**: Python 3.12+ (local 3.15, Render 3.13); JavaScript (ES2022 modules, no build step)

**Primary Dependencies**: FastAPI, Uvicorn, google-genai (backend); `@google/genai` pinned ES module from a CDN (browser)

**Storage**: N/A - nothing persisted (FR-015); in-memory state only (lock-out counter, access tokens)

**Testing**: pytest + FastAPI TestClient (httpx) for backend; manual Gherkin acceptance for UI/audio

**Target Platform**: Safari on iPhone (primary), Chrome/Edge on Windows (development); Linux server on Render

**Project Type**: web application (small backend + static frontend served by the same service)

**Performance Goals**: greeting ≤ 5 s after Start (SC-001); partner reply ≤ 2 s in 9/10 turns (SC-002); feedback ≤ 15 s (SC-004)

**Constraints**: zero cost (free tiers only); microphone requires HTTPS or localhost; audio only after a tap; Live free tier 65,000 tokens/min; Render free tier sleeps when idle

**Scale/Scope**: 1 user, 1 session at a time, ~10 min/day; ~3 screens

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|-----------|-------|--------|
| I. Simplicity First | 3 runtime Python deps + 1 browser SDK, no frontend framework, no database, no build step; one deployable service | PASS |
| II. Free Tier First | `gemini-4-live` and `gemini-2.5-flash-lite` free tier; Render free hosting; no paid service chosen | PASS |
| III. Mobile First | Safari-compatible Web Audio APIs; audio starts in the Start tap handler; Render gives HTTPS; desktop works via localhost | PASS |
| IV. Secrets Stay Secret | API key and passcode only in env vars / gitignored `.env`; browser gets one-use ephemeral tokens; system instruction locked server-side | PASS |
| V. Testable by Design | every user story has Gherkin acceptance scenarios; pytest covers passcode, lock-out, tokens, API, feedback parsing | PASS |
| Additional constraints | all code/docs in English; stack chosen here, not in the constitution | PASS |

**Post-design re-check (after Phase 1)**: PASS - design artifacts add no dependencies, storage or
services beyond the table above. Tunable values are centralised in `backend/app/config.py`.

## Project Structure

### Documentation (this feature)

```text
specs/001-voice-conversation-practice/
├── spec.md              # Feature specification
├── plan.md              # This file
├── research.md          # Phase 0: decisions R1-R10
├── data-model.md        # Phase 1: entities, state transitions
├── quickstart.md        # Phase 1: run, test, deploy, manual validation
├── contracts/
│   └── api.md           # Phase 1: backend HTTP API
├── checklists/
│   └── requirements.md  # Spec quality checklist
└── tasks.md             # Phase 2 (/speckit-tasks - not created yet)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── main.py          # FastAPI app: routes, static files
│   ├── config.py        # ALL tunable values + env var reading
│   ├── access.py        # passcode check, lock-out, access tokens
│   ├── gemini.py        # ephemeral Live token + feedback analysis calls
│   └── prompts.py       # partner system instruction, feedback instruction
├── tests/
│   ├── test_access.py   # passcode, lock-out, token expiry (fake clock)
│   ├── test_api.py      # endpoints and status codes (Gemini faked)
│   └── test_feedback.py # feedback JSON validation, "not enough speech"
├── requirements.txt     # runtime deps
└── requirements-dev.txt # + pytest, httpx

frontend/
├── index.html           # 4 views: passcode, start, session, feedback
├── styles.css           # mobile-first styles
├── app.js               # view switching, API calls, session timer, transcript
├── live.js              # Gemini Live connection (SDK), message handling
├── audio.js             # mic capture, 16 kHz PCM, WAV encoding, 24 kHz playback
└── pcm-worklet.js       # AudioWorklet processor (capture)

.env.example             # GEMINI_API_KEY=, APP_PASSCODE=
```

**Structure Decision**: web application with `backend/` and `frontend/` folders, but one
deployable service: FastAPI serves `frontend/` as static files, so there is one URL, one origin
and no CORS. Folders are flat (no `models/`, `services/` layers) because the app is small
(Principle I).

### Central configuration (`backend/app/config.py`)

| Setting | Default | Source |
|---------|---------|--------|
| `SESSION_SECONDS` | 300 | FR-007 |
| `WRAP_UP_AT_SECONDS` | 280 | research R5 |
| `HARD_STOP_SECONDS` | 330 | research R5 |
| `MAX_ATTEMPTS` | 5 | FR-017 |
| `LOCKOUT_SECONDS` | 300 | FR-017 |
| `ACCESS_TOKEN_TTL_SECONDS` | 3600 | research R7 |
| `LIVE_MODEL` | `gemini-4-live` | research R1 |
| `LIVE_VOICE` | empty = the model's default voice (optional prebuilt voice name) | research R1 |
| `FEEDBACK_MODEL` | `gemini-2.5-flash-lite` | research R6 |
| `MAX_AUDIO_BYTES` | 15 MB | contracts |
| `MIN_USER_WORDS` | 15 | spec edge case "almost nothing said" |
| `TALK_MODES` | `auto`, `button` (default `auto`) | FR-018, research R12 |
| `AUTO_SILENCE_MS` | 2000 | FR-019, research R12 |
| `GEMINI_API_KEY`, `APP_PASSCODE` | env vars only | Principle IV |

Session timing values are sent to the browser in the `/api/unlock` response, so the frontend has
no hard-coded numbers.

### Main flows

1. **Unlock**: passcode view → `POST /api/unlock` → access token in a JS variable.
2. **Start**: choose talk mode → tap Start → create AudioContext + mic → `POST /api/live-token` (with `talk_mode`) → connect to Gemini
   Live → send a short "start the conversation" message so the partner speaks first (FR-003).
3. **Talk**: mic PCM chunks → Live (button mode: only between `activityStart` on "Speak" and `activityEnd` on "Done"); audio replies → playback queue; transcription fragments →
   transcript; `interrupted` → clear playback.
4. **End**: 4:40 wrap-up message → goodbye → close (or End tap / 5:30 hard stop / error).
5. **Feedback**: `POST /api/feedback` with transcript + WAV → render mistakes, pronunciation,
   tips (EN + PL) and transcript → "New conversation".

### Key risks

| Risk | Mitigation |
|------|------------|
| Safari audio quirks (sample rates, echo, autoplay) | first iPhone test right after the first working desktop version |
| Free-tier limits or model IDs change | IDs in config; clear "service limit reached" message (FR-013) |
| Pronunciation notes are approximate | accepted in spec assumptions (best-effort) |
| Render cold start | server wakes on the passcode screen, before Start |

## Complexity Tracking

No constitution violations - nothing to justify.

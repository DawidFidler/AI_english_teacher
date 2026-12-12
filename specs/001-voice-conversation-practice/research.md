# Research: Daily Voice Conversation Practice (MVP)

**Date**: 2026-12-12
**Feature**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

Each item: Decision / Rationale / Alternatives considered. Facts were checked against the
official Gemini API docs (aistudio.google.com/docs: live-api/ephemeral-tokens,
live-api/capabilities, rate-limits, pricing) on 2026-12-12. Model IDs and free-tier limits change
often, so they live in config and must be re-checked at implementation time.

## R1. Real-time voice conversation

- **Decision**: Gemini Live API, model `gemini-4-live` (native audio in and out), with
  `input_audio_transcription` and `output_audio_transcription` enabled to build the transcript.
- **Rationale**: speech-to-speech in one model gives the lowest latency (spec SC-002) and natural
  turn-taking with interruptions. The pricing page lists `gemini-4-live` as "Free of charge" on
  the free tier (Constitution II). Free-tier limit: 65,000 tokens per minute, no RPM/RPD limit
  listed - enough for one user talking 5 minutes.
- **Alternatives considered**:
  - OpenAI Realtime API - no free tier (about $0.02-0.15/min), violates Principle II.
  - Cascade (browser speech recognition + text LLM + browser speech synthesis) - free, but slower
    turns, robotic voice, and Safari's speech recognition is unreliable. Kept as a fallback idea.
  - `gemini-3.8-live`, `gemini-3.1-flash-live-preview` - older or preview; no advantage.
- **Note**: free-tier traffic may be used by Google to improve its products. The owner accepted
  this on 2026-12-12.

## R2. Keeping the API key secret while the browser talks to Gemini directly

- **Decision**: ephemeral tokens. The backend calls `client.auth_tokens.create(...)` (google-genai
  SDK, `api_version="v1beta"`) with `uses=1`, `new_session_expire_time` = 1 min,
  `expire_time` = 30 min and `live_connect_constraints` that lock the model, voice and the system
  instruction. The browser connects to Gemini Live with the token, never the API key.
- **Rationale**: Constitution IV - the key stays on the server. Audio goes browser ↔ Gemini
  directly, so the backend does not have to relay audio (simpler, lower latency, fits a free host).
  Locking the system instruction in the token means the conversation rules (B1 level, no
  corrections) cannot be changed from the browser.
- **Alternatives considered**: backend proxies the whole audio WebSocket - hides everything, but
  adds latency and a long-running WebSocket server that free hosts handle poorly.

## R3. Browser client for Gemini Live

- **Decision**: the official `@google/genai` JavaScript SDK, loaded as an ES module from a CDN
  with a pinned version (no build step, no Node.js). Connect with
  `new GoogleGenAI({ apiKey: token, httpOptions: { apiVersion: "v1beta" } })` and
  `ai.live.connect(...)`.
- **Rationale**: the SDK handles the WebSocket endpoint and message protocol, which is the most
  error-prone part. One pinned import is simpler than hand-writing the protocol (Principle I).
- **Alternatives considered**: raw WebSocket with `access_token` query parameter - zero
  dependencies but the endpoint and message format would have to be maintained by hand.

## R4. Audio on iPhone Safari

- **Decision**:
  - Create the `AudioContext` and call `getUserMedia({ audio: { echoCancellation: true,
    noiseSuppression: true } })` only inside the Start tap handler (Principle III, FR-002).
  - Capture with an `AudioWorklet`, downsample to 16 kHz, convert to 16-bit little-endian PCM,
    send in ~100 ms chunks as `audio/pcm;rate=16000`.
  - Play replies (24 kHz PCM) by scheduling `AudioBuffer`s back-to-back; on an `interrupted`
    message stop and clear the queue.
- **Rationale**: these are the formats the Live API expects; AudioWorklet and Web Audio work in
  current Safari. Echo cancellation prevents the partner hearing itself through the speaker.
- **Risk**: Safari audio quirks are the biggest technical risk; test on the iPhone early
  (quickstart step "first iPhone test").

## R5. Session length and polite ending

- **Decision**: the browser runs the 5:00 timer (value from config). At 4:40 it sends a text
  message to the session: "Time is almost up - please say a short, friendly goodbye now." After
  the goodbye turn completes, or at a hard stop of 5:30, the session closes. End button closes
  immediately.
- **Rationale**: simple, fully client-side, satisfies FR-007/FR-008. Audio-only Live sessions last
  up to 15 minutes, so 5 minutes is far below the limit (no session resumption needed).

## R6. Feedback analysis (mistakes, pronunciation, tips)

- **Decision**: after the session the browser sends the transcript plus the **user's own recorded
  audio** (16 kHz mono WAV, ~10 MB for 5 minutes, base64 in JSON) to the backend. The backend
  calls a Flash model (default `gemini-3.5-flash-lite`, free tier, accepts audio input) with a
  JSON response schema and returns a Feedback Report.
- **Rationale**: a text-only model would see only the transcript and could not comment on
  pronunciation. Sending the audio lets the model hear the user. Structured JSON output makes the
  result easy to render and to test. The model ID is in config because cheaper/newer models
  appear often.
- **Alternatives considered**:
  - Ask the Live model for feedback at the end - mixes roles, output is spoken and hard to parse.
  - Azure Pronunciation Assessment - precise phoneme scores, but another account and API; out
    of scope for the MVP (spec assumption: best-effort notes).

## R7. Passcode, lock-out and access to the API

- **Decision**:
  - Passcode in env var `APP_PASSCODE`; compared on the server with `hmac.compare_digest`.
  - After 5 wrong attempts in a row: refuse for 300 s (values in config).
  - A correct passcode returns a random **access token** (valid 60 min) kept only in a
    JavaScript variable (not localStorage/cookies), so reopening the app asks again (FR-014,
    FR-016). `/api/live-token` and `/api/feedback` require it.
  - Attempt counter and access tokens are kept in server memory.
- **Rationale**: smallest design that meets FR-014, FR-016, FR-017. One user, one server
  instance - no database needed.
- **Trade-off**: a server restart (or free-host sleep) resets the counter and logs the user out.
  Acceptable for a single personal user.

## R8. Backend framework and hosting

- **Decision**: FastAPI + Uvicorn, Python 3.12+ (code compatible with 3.12-3.15). The same app
  serves the static frontend, so there is one deployable service, one origin, no CORS.
  Hosting: Render free web service (deploy from GitHub, HTTPS included, no credit card).
- **Rationale**: owner knows Python and API testing; FastAPI has built-in request validation and
  a test client for pytest. Render free tier fits Principle II and III (HTTPS).
- **Trade-off**: Render free services sleep after inactivity; the first request can take up to
  about a minute. The passcode screen is the first request, so the server wakes up before the
  user taps Start and SC-001 (greeting within 5 s of Start) is not affected.
- **Alternatives considered**: Vercel/Cloudflare serverless - no in-memory state between
  requests (lock-out would need a store); Fly.io/Koyeb/Cloud Run - credit card required.

## R9. Dependencies

- **Decision**: runtime: `fastapi`, `uvicorn`, `google-genai`. Dev: `pytest`, `httpx` (needed by
  FastAPI's TestClient). Browser: `@google/genai` (pinned CDN import). Audio upload as base64
  JSON, so no `python-multipart`.
- **Rationale**: Principle I - every dependency has a clear purpose.

## R10. Testing approach

- **Decision**: pytest for backend logic: passcode check, lock-out timing (with an injectable
  clock), access-token validation, API status codes, feedback JSON parsing/validation. Gemini
  calls are replaced with fakes in tests. Frontend and audio are verified manually with the
  spec's Gherkin scenarios (quickstart.md).
- **Rationale**: Principle V - automated tests where logic lives, manual acceptance for
  audio/UX that is hard to automate.

## R11. Update during implementation (2026-12-12): ephemeral token API version

- **Finding**: the docs show `api_version="v1beta"`, but the pinned JS SDK (`@google/genai` 3.9.0)
  warns that its ephemeral-token support is `v1alpha` only, and connects to the
  `BidiGenerateContentConstrained` endpoint with `access_token`.
- **Decision**: `LIVE_API_VERSION = "v1alpha"` in `backend/app/config.py`, used both for creating
  the token and (via the `/api/live-token` response) for the browser connection. If the first
  real test fails, switch this one value to `v1beta`.
- **Lesson**: when docs and code disagree, the code of the pinned library is the better source -
  and the value belongs in config so it is a one-line change.

## R12. Turn-taking: patient automatic mode and button mode (2026-12-12, after first real test)

- **Problem**: with default voice activity detection (VAD) the partner replied during short
  thinking pauses (spec FR-019, FR-020).
- **Decision**: two talk modes, chosen per session; the backend creates the ephemeral token
  with the matching `realtime_input_config` (it is locked in the token):
  - `auto`: `automatic_activity_detection` with `end_of_speech_sensitivity = END_SENSITIVITY_LOW`
    and `silence_duration_ms = 2000` (config `AUTO_SILENCE_MS`).
  - `button`: `automatic_activity_detection.disabled = true`; the browser sends
    `activityStart` on "Speak" and `activityEnd` on "Done", and sends microphone audio only
    between them. Default `activity_handling` (start of activity interrupts the partner) gives
    the "tap Speak to interrupt" behaviour.
- **Rationale**: both are built into the Live API (checked in `google-genai` 3.9.0 types and the
  pinned JS SDK) - no extra service or dependency. Tap-to-toggle (not press-and-hold) is easier
  on a phone.
- **Alternatives considered**: only a longer silence (simplest, but a very slow speaker may still
  be cut off); prompt-only instruction "wait longer" (the model cannot control VAD).

## R13. Feedback model replaced (2026-12-12, found in the first real feedback test)

- **Finding**: `gemini-2.5-flash-lite` returns `404 NOT_FOUND` - "no longer available to new
  users"; Google suggests `gemini-3.5-flash-lite`.
- **Decision**: `FEEDBACK_MODEL = "gemini-3.5-flash-lite"` (free tier). Checked with a real call:
  correct JSON report in about 3 seconds. R6 and the plan updated to the new name.
- **Lesson**: model IDs change often - keep them in config (done) and log the real cause of a
  503 on the server (added), so the friendly user message does not hide it.

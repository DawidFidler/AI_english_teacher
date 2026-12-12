# API Contract: Backend HTTP API

**Feature**: [../spec.md](../spec.md) | **Data model**: [../data-model.md](../data-model.md)

Base URL: the app's own origin (frontend and API are served by the same service).
All bodies are JSON. Errors use `{"error": "<code>", "message": "<human text>"}`.

## `GET /`

Serves the frontend (`index.html` and static files). No authentication.

## `GET /healthz`

`200 {"status": "ok"}` - used by the host and to wake a sleeping server.

## `POST /api/unlock`

Checks the passcode (FR-014, FR-016, FR-017).

Request:

```json
{ "passcode": "string" }
```

Responses:

| Status | Body | When |
|--------|------|------|
| 200 | `{"access_token": "...", "expires_in": 3600, "session_seconds": 300, "wrap_up_at_seconds": 280, "hard_stop_seconds": 330}` | correct passcode, not locked |
| 401 | `{"error": "wrong_passcode", "message": "...", "attempts_left": 3}` | wrong passcode |
| 429 | `{"error": "locked", "message": "...", "retry_after_seconds": 240}` | locked out (also sent with `Retry-After` header) |
| 422 | validation error | missing/invalid body |

## `POST /api/live-token`

Creates a one-use ephemeral Gemini Live token. Requires `Authorization: Bearer <access_token>`.

Response `200`:

```json
{ "token": "auth_tokens/...", "model": "gemini-4-live", "expires_at": "2026-12-12T12:30:00Z" }
```

| Status | When |
|--------|------|
| 401 `{"error": "unauthorized"}` | missing, unknown or expired access token |
| 503 `{"error": "service_unavailable"}` | Gemini refused (e.g. free-tier limit reached) |

The token is locked to the model, voice, response modality AUDIO, transcription settings and the
server-side system instruction (see research R2).

## `POST /api/feedback`

Analyses a finished session. Requires `Authorization: Bearer <access_token>`.

Request:

```json
{
  "turns": [ { "speaker": "partner", "text": "Hi! How was your day?" },
             { "speaker": "user", "text": "It was good, I go to work." } ],
  "audio_wav_base64": "UklGR..."
}
```

- `turns`: 0-500 items; `speaker` is `"user"` or `"partner"`.
- `audio_wav_base64`: optional; 16 kHz mono 16-bit WAV of the user's microphone; max 15 MB
  decoded.

Response `200`: a `FeedbackReport` (see data model):

```json
{
  "enough_speech": true,
  "mistakes": [ { "original": "I go to work", "corrected": "I went to work",
                  "explanation_en": "Use past simple for finished actions.",
                  "explanation_pl": "Używaj czasu przeszłego dla zakończonych czynności." } ],
  "pronunciation": [ { "phrase": "comfortable", "note_en": "...", "note_pl": "..." } ],
  "tips": [ { "text_en": "...", "text_pl": "..." } ]
}
```

| Status | When |
|--------|------|
| 401 | missing, unknown or expired access token |
| 413 | audio too large |
| 422 | invalid body |
| 503 | Gemini unavailable or returned invalid JSON after one retry |

If the user's turns contain fewer than `MIN_USER_WORDS` (15) words, the response is `200` with `enough_speech: false` and empty
lists (no Gemini call needed).

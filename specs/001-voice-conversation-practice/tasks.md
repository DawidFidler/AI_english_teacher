---

description: "Task list for feature 001 - Daily Voice Conversation Practice (MVP)"
---

# Tasks: Daily Voice Conversation Practice (MVP)

**Input**: Design documents from `specs/001-voice-conversation-practice/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api.md, quickstart.md

**Tests**: Standard mode (not test-first). Per Constitution Principle V, pytest tasks for backend
logic follow the related implementation inside each phase. UI and audio are validated manually
with the Gherkin scenarios from spec.md.

**Organization**: Tasks are grouped by user story so each story can be implemented and tested
on its own.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on unfinished tasks)
- **[Story]**: Which user story the task belongs to (US1, US2, US3)
- Paths follow plan.md: `backend/app/`, `backend/tests/`, `frontend/`

**Note on the passcode**: the basic passcode gate (`/api/unlock` + access token) is in Phase 2
(Foundational) because every AI call needs it (Constitution IV: no AI usage without a valid
passcode). Phase 5 (US3) adds the lock-out and the remaining passcode behaviour.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project skeleton and dependencies

- [X] T001 Create folders `backend/app/`, `backend/tests/`, `frontend/` with an empty `backend/app/__init__.py`, per plan.md "Source Code"
- [X] T002 [P] Create `backend/requirements.txt` (fastapi, uvicorn, google-genai) and `backend/requirements-dev.txt` (`-r requirements.txt`, pytest, httpx), per research.md R9
- [X] T003 [P] Create `.env.example` in the repository root with empty `GEMINI_API_KEY=` and `APP_PASSCODE=`
- [X] T004 Create the local virtual environment and install dev dependencies with uv, per quickstart.md step 2; confirm `python -c "import fastapi, google.genai"` works (`backend/requirements-dev.txt`)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Config, passcode gate, app skeleton and the 4-view frontend shell

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T005 Implement `backend/app/config.py`: every setting from plan.md "Central configuration" as module-level constants; read `GEMINI_API_KEY` and `APP_PASSCODE` from environment variables and fail with a clear error at startup if either is missing
- [X] T006 Implement `backend/app/access.py`: `AccessGuard` class with an injectable clock; passcode check using `hmac.compare_digest`; issue random 32-byte URL-safe access tokens valid `ACCESS_TOKEN_TTL_SECONDS`; validate and drop expired tokens (data-model.md `AccessGuard.access_tokens`). No lock-out yet
- [X] T007 Implement `backend/app/main.py`: FastAPI app, `GET /healthz`, `POST /api/unlock` (200 with `access_token`, `expires_in`, `session_seconds`, `wrap_up_at_seconds`, `hard_stop_seconds`; 401 `wrong_passcode`; 422) per contracts/api.md, a reusable `require_access` dependency reading `Authorization: Bearer`, error body format `{"error", "message"}`, and static serving of `frontend/` at `/`
- [X] T008 [P] Write `backend/tests/conftest.py` (test env vars, fake clock, TestClient fixture) and `backend/tests/test_access.py`: correct/wrong passcode, token issued, token expires after TTL, unknown token rejected
- [X] T009 Write `backend/tests/test_api.py`: `/healthz` 200; `/api/unlock` 200 body shape, 401 wrong passcode, 422 missing body
- [X] T010 [P] Create `frontend/index.html` with four views (passcode, start, session, feedback), only one visible at a time; load `app.js` as an ES module
- [X] T011 [P] Create `frontend/styles.css`: mobile-first layout, large touch targets, readable on iPhone and desktop
- [X] T012 Implement view switching and the passcode form in `frontend/app.js`: call `POST /api/unlock`, keep the access token and timing values only in JavaScript variables (never localStorage/cookies, FR-016), show the error message on 401, show the start view on success
- [X] T013 Run the app locally per `specs/001-voice-conversation-practice/quickstart.md` step 2 and run `pytest backend/tests`; confirm passcode → start view works in Chrome/Edge

**Checkpoint**: the app runs, is protected by the passcode, and shows the start view

---

## Phase 3: User Story 1 - Have a short spoken conversation (Priority: P1) 🎯 MVP

**Goal**: tap Start and talk with the AI partner for 5 minutes; partner leads, never corrects, ends politely

**Independent Test**: unlock, tap Start, talk 5 minutes; partner greets within 5 s, follows up, says goodbye at the end; End works at any time

- [X] T014 [P] [US1] Write the partner system instruction in `backend/app/prompts.py`: friendly conversation partner, speaks first, everyday topics, open and follow-up questions, B1 vocabulary, never corrects mistakes, gently re-asks when the user is silent, stays in English if the user speaks Polish, says a short goodbye when asked to wrap up (FR-003 to FR-006)
- [X] T015 [US1] Implement `create_live_token()` in `backend/app/gemini.py`: `genai.Client(http_options={"api_version": "v1beta"})`, `client.auth_tokens.create` with `uses=1`, `new_session_expire_time` 1 min, `expire_time` 30 min and `live_connect_constraints` locking `LIVE_MODEL`, `LIVE_VOICE`, AUDIO response modality, input and output audio transcription and the system instruction, per research.md R2; raise a dedicated error when Gemini refuses
- [X] T016 [US1] Add `POST /api/live-token` to `backend/app/main.py` using `require_access`; 200 `{token, model, expires_at}`, 401 `unauthorized`, 503 `service_unavailable`, per contracts/api.md
- [X] T017 [US1] Extend `backend/tests/test_api.py` for `/api/live-token` with a faked `create_live_token`: 200 body shape, 401 without/with expired token, 503 when Gemini refuses
- [X] T018 [P] [US1] Implement the capture `AudioWorkletProcessor` in `frontend/pcm-worklet.js` (forwards microphone frames to the main thread)
- [X] T019 [US1] Implement `frontend/audio.js`: start microphone with echo cancellation and noise suppression; downsample to 16 kHz 16-bit little-endian PCM in ~100 ms chunks; keep the user's PCM for the session (data-model.md `ConversationSession.userAudio`); encode a WAV; play 24 kHz PCM replies as a back-to-back queue with a `clear()` for interruptions, per research.md R4
- [X] T020 [US1] Implement `frontend/live.js`: import the pinned `@google/genai` ES module from a CDN, connect with the ephemeral token (`apiVersion: "v1beta"`), send audio chunks as `audio/pcm;rate=16000`, send text messages, and emit events for audio, input/output transcription, interrupted, turn complete, close and error; merge transcription fragments into turns and append them to data-model.md `ConversationSession.turns` (each with data-model.md `TranscriptTurn.speaker`, `TranscriptTurn.text`)
- [X] T021 [US1] Implement the session flow in `frontend/app.js`: inside the Start tap handler create the AudioContext and start the microphone, request `/api/live-token`, connect, then send a short kick-off message so the partner speaks first; set data-model.md `ConversationSession.startedAt` when the Live connection opens; follow the state transitions in data-model.md `ConversationSession` (idle → connecting → active)
- [X] T022 [US1] Implement timing and ending in `frontend/app.js`: show remaining time; at `wrap_up_at_seconds` send the wrap-up message; close after the goodbye turn completes or at `hard_stop_seconds`; End button closes immediately; set data-model.md `ConversationSession.endedAt` and `ConversationSession.endReason`
- [X] T023 [US1] Implement error handling in `frontend/app.js`: microphone denied, connection lost, service limit (503) → friendly messages (FR-013); end the session when the page is hidden (phone locked / app switched); every ending, including errors, goes to feedback_loading with the turns spoken so far (data-model.md state transitions)
- [X] T024 [US1] Validate all User Story 1 Gherkin scenarios in `specs/001-voice-conversation-practice/spec.md` and related edge cases manually on desktop (quickstart.md step 4)
- [X] T025 [US1] Deploy to Render and run the first iPhone test per `specs/001-voice-conversation-practice/quickstart.md` steps 5-6: partner audible, no echo, user understood, timer and End work

**Checkpoint**: daily speaking practice works on desktop and iPhone - usable MVP

---

## Phase 3b: User Story 1 change - patient turn-taking (FR-018 to FR-020)

**Goal**: the partner no longer interrupts short thinking pauses; optional button talk mode

**Independent Test**: automatic mode - pause ~1 s mid-sentence, partner stays silent; button
mode - stay silent 10 s after "Speak", partner waits; "Done" → partner replies

**Note**: added after the first real conversation (spec Clarifications). Task IDs continue
after T040 so existing IDs stay stable.

- [X] T041 [US1] Add `TALK_MODES` and `AUTO_SILENCE_MS` to `backend/app/config.py` (plan.md "Central configuration")
- [X] T042 [US1] In `backend/app/gemini.py`, make `create_live_token(api_key, talk_mode)` lock the matching `realtime_input_config` per research.md R12 (auto: low end-of-speech sensitivity + `AUTO_SILENCE_MS`; button: automatic activity detection disabled) and return `talk_mode`
- [X] T043 [US1] Accept optional body `{"talk_mode": "auto" | "button"}` in `POST /api/live-token` in `backend/app/main.py` (default `auto`, other values → 422), per contracts/api.md
- [X] T044 [US1] Extend `backend/tests/test_api.py`: default mode is `auto`, `button` is passed through, invalid mode → 422; add a unit test that the auto and button configs from `backend/app/gemini.py` contain the expected settings
- [X] T045 [P] [US1] Add a talk-mode choice (automatic / button) to the start view and a "Speak"/"Done" toggle button to the session view in `frontend/index.html` and `frontend/styles.css`
- [X] T046 [US1] In `frontend/live.js` add `startActivity()` / `endActivity()` (`activityStart` / `activityEnd`); in `frontend/app.js` send the chosen `talk_mode`, store data-model.md `ConversationSession.talkMode`, and in button mode send microphone audio only while data-model.md `ConversationSession.userSpeaking` is true; "Speak" also clears partner playback
- [X] T047 [US1] Validate the new talk-mode Gherkin scenarios in `specs/001-voice-conversation-practice/spec.md` manually on desktop (SC-008)

**Checkpoint**: both talk modes work; ready for deployment (T025)

---

## Phase 4: User Story 2 - Review feedback after the conversation (Priority: P2)

**Goal**: after the session, show mistakes, pronunciation notes, tips (English + Polish) and the transcript

**Independent Test**: say "I go to cinema yesterday" during a session; it appears on the feedback screen with a correction and EN + PL explanation; transcript is shown

- [X] T026 [P] [US2] Write the feedback instruction in `backend/app/prompts.py`: analyse only the user's turns; for each mistake give original, corrected, short B1 English explanation and Polish translation; pronunciation notes from the audio; 2-3 tips in English and Polish; ignore punctuation and capital letters (FR-011, FR-012, FR-021)
- [X] T027 [US2] Implement Pydantic models and `analyse_feedback()` in `backend/app/gemini.py`: models for data-model.md `FeedbackReport.enough_speech`, `FeedbackReport.mistakes`, `FeedbackReport.pronunciation`, `FeedbackReport.tips`, `Mistake.original`, `Mistake.corrected`, `Mistake.explanation_en`, `Mistake.explanation_pl`, `PronunciationNote.phrase`, `PronunciationNote.note_en`, `PronunciationNote.note_pl`, `Tip.text_en`, `Tip.text_pl`; call `FEEDBACK_MODEL` with the transcript and inline WAV audio, JSON response schema, one retry on invalid JSON, per research.md R6
- [X] T028 [US2] Add `POST /api/feedback` to `backend/app/main.py` using `require_access`: validate `turns` (0-500, speaker `user`/`partner`) and audio size (`MAX_AUDIO_BYTES` → 413); return `enough_speech: false` with empty lists without calling Gemini when the user's turns contain fewer than `MIN_USER_WORDS` words (data-model.md `FeedbackReport.enough_speech`); 503 on Gemini failure, per contracts/api.md
- [X] T029 [US2] Write `backend/tests/test_feedback.py` with a faked Gemini: valid report returned, invalid JSON retried then 503, not-enough-speech shortcut at `MIN_USER_WORDS` - 1 and `MIN_USER_WORDS` words, 413 for large audio, 422 for bad speaker, 401 without token
- [X] T030 [US2] Implement the feedback flow in `frontend/app.js`: after the session ends show a loading state, send transcript + WAV (base64) to `/api/feedback`, render mistakes, pronunciation notes and tips in English with Polish below, the labelled transcript, a "no mistakes" message for an empty list, a "not enough speech" message, and the "New conversation" action back to the start view; on 401/503 from `/api/feedback` show a friendly message (FR-013) and still show the transcript
- [X] T031 [P] [US2] Add feedback view styles to `frontend/styles.css` (mistake cards, EN/PL text, transcript bubbles)
- [X] T048 [US2] Fix found in testing: when the session ends while the user is still speaking, close the user's turn (`activityEnd` / `audioStreamEnd`) and wait up to 3 s for the last input transcription before closing, in `frontend/app.js` and `frontend/live.js` (FR-010)
- [X] T032 [US2] Validate all User Story 2 Gherkin scenarios in `specs/001-voice-conversation-practice/spec.md` manually on desktop and iPhone; check feedback appears within 15 s (SC-004)

**Checkpoint**: conversation + feedback work end to end

---

## Phase 5: User Story 3 - Unlock the app with a passcode (Priority: P3)

**Goal**: passcode required on every open, with a lock-out after repeated wrong attempts

**Independent Test**: wrong code rejected; right code works; reopening asks again; 5 wrong codes → locked for 5 minutes

- [X] T033 [US3] Add the lock-out to `backend/app/access.py`: count consecutive failures, lock for `LOCKOUT_SECONDS` after `MAX_ATTEMPTS`, refuse even a correct passcode while locked, reset after the lock expires or after a correct passcode (data-model.md `AccessGuard.failed_attempts`, `AccessGuard.locked_until`, FR-017)
- [X] T034 [US3] Update `POST /api/unlock` in `backend/app/main.py`: 401 includes `attempts_left`; 429 `locked` with `retry_after_seconds` and a `Retry-After` header, per contracts/api.md
- [X] T035 [US3] Extend `backend/tests/test_access.py` and `backend/tests/test_api.py` with the fake clock: lock after 5 failures, correct passcode refused while locked, unlock after expiry, `attempts_left` values, 429 body and header
- [X] T036 [US3] Update the passcode view in `frontend/app.js`: show attempts left and a "try again in N minutes" message on 429
- [X] T037 [US3] Validate all User Story 3 Gherkin scenarios in `specs/001-voice-conversation-practice/spec.md` manually, including "passcode is required again after reopening" on iPhone

**Checkpoint**: all three user stories work independently

---

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T038 [P] Update `README.md`: what the app is, link to quickstart.md, required environment variables, link to docs/learning
- [X] T039 Security check: confirm `.env` is untracked and no API key or passcode value appears anywhere in the repository (`git grep`) or in `frontend/` files (Constitution IV)
- [ ] T040 Run `pytest backend/tests` and the full quickstart.md validation on the deployed iPhone version; record SC-001 to SC-005 observations in `specs/001-voice-conversation-practice/checklists/acceptance.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: no dependencies
- **Foundational (Phase 2)**: depends on Setup - blocks all user stories
- **US1 (Phase 3)**: depends on Foundational
- **US1 change (Phase 3b)**: depends on Phase 3; do it before T025 so the iPhone test covers it
- **US2 (Phase 4)**: depends on Foundational; needs a finished session from US1 to be useful end to end, but its backend tasks (T026-T029) can be built in parallel with US1
- **US3 (Phase 5)**: depends on Foundational only - independent of US1 and US2
- **Polish (Phase 6)**: after the desired stories are done

### Story completion order

```
Setup → Foundational → US1 (MVP) → US2 → US3 → Polish
                    └→ US3 can be done any time after Foundational
```

### Within each story

- prompts/models → Gemini integration → endpoint → pytest → frontend → manual validation

## Parallel Opportunities

- Setup: T002 and T003
- Foundational: T008 alongside T010 and T011 (different files)
- US1: T014 and T018 at the start
- US2: T026 and T031 at the start; T026-T029 (backend) can run while US1 frontend work is in progress

### Parallel example: User Story 1

```text
Task: "T014 [P] [US1] Partner system instruction in backend/app/prompts.py"
Task: "T018 [P] [US1] Capture AudioWorkletProcessor in frontend/pcm-worklet.js"
```

## Implementation Strategy

### MVP first (User Story 1 only)

1. Phase 1 Setup → Phase 2 Foundational
2. Phase 3 (US1) → **stop and validate**: desktop, then iPhone (T025)
3. Use it daily - the core value already works

### Incremental delivery

1. + US2 → feedback after each conversation
2. + US3 → lock-out protection
3. Polish → README, security check, acceptance record

## Notes

- Commit after each task or small group of tasks
- Stop at any checkpoint to validate the story on its own
- Model IDs and free-tier limits may change - adjust `backend/app/config.py`, not the code

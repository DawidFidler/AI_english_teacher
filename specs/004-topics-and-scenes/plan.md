# Implementation Plan: Topics and Scenes

**Branch**: `feature/004-topics-and-scenes` | **Date**: 2026-12-13 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Let the user choose what to talk about. A catalogue of 8 topics and 8 role-play scenes, plus
"Free chat" with random opening angles and "Surprise me", lives in one new backend module
(`backend/app/topics.py`). The server builds Fidgy's system instruction from the existing base
rules plus one section for the chosen entry and locks it into the Live token, as today. The
unlock response carries the catalogue (ids, names, groups) for the start screen; the live-token
request carries `topic_id`. The start screen shows the choice as a card that opens a panel of
bubbles; the last choice is kept in `localStorage`, and the session screen shows the topic name.
Added after the owner's review: the session length (3 / 5 / 10 min, default 5) is chosen with
bubbles, validated by the server and drives the time bar, wrap-up and hard stop; the talk mode
becomes bubbles too, so the start screen fits small phones. No new dependencies, no extra AI calls.

## Technical Context

**Language/Version**: unchanged - Python 3.13 (Render) / 3.15 (local); plain JavaScript, HTML, CSS

**Primary Dependencies**: unchanged - FastAPI, Uvicorn, google-genai; Python `random` (standard
library) for free-chat angles and "Surprise me"

**Storage**: the last choice in the browser's `localStorage` (one key); nothing on the server

**Testing**: pytest for the catalogue, the instruction builder and the API changes; manual
validation of the Gherkin scenarios by talking with Fidgy (quickstart.md)

**Target Platform**: iPhone Safari / installed app (primary), desktop Chrome/Edge (development)

**Project Type**: web application (existing `backend/` + `frontend/`)

**Performance Goals**: no change - one Live token and one feedback call per session (FR-012)

**Constraints**: zero cost; all prompts stay on the server (FR-010); start screen still fits
375 x 812 without scrolling (feature 002 SC-007)

**Scale/Scope**: one user; 18 choices; 1 new backend module, small changes to 4 files

## Central configuration (tunable values)

| Name | Where | Value | Source |
|------|-------|-------|--------|
| `TOPICS` | `backend/app/topics.py` | 8 topics (name, guidance) | FR-002 |
| `SCENES` | `backend/app/topics.py` | 8 scenes (name, Fidgy's role, user's role, setting) | FR-003 |
| `FREE_CHAT_ANGLES` | `backend/app/topics.py` | about 12 everyday opening angles | FR-006 |
| `DEFAULT_TOPIC_ID` | `backend/app/topics.py` | `"free_chat"` | FR-009 |
| Storage key | `frontend/app.js` (`TOPIC_STORAGE_KEY`) | `"fidgy.topic"` | FR-009 |
| `SESSION_LENGTHS_SECONDS` | `backend/app/config.py` | `(180, 300, 600)`; default `SESSION_SECONDS = 300` | FR-013 |
| `WRAP_UP_LEAD_SECONDS`, `HARD_STOP_GRACE_SECONDS` | `backend/app/config.py` | 20, 30 (as before: 280 / 330 for 5 min) | FR-014 |
| Topic icons | `backend/app/topics.py` (`icon` per entry) | one emoji each | FR-016 |
| Scene steps | `backend/app/topics.py` (`steps` per scene) | 5-6 parts each | FR-019 |
| `NUDGE_MESSAGE` | `backend/app/prompts.py` | asks Fidgy to continue with a new simple question | FR-020 |
| `NUDGE_AFTER_SECONDS`, `NUDGE_VOICE_LEVEL` | `frontend/app.js` | 10 s, microphone RMS 0.03 | FR-020, research R7 |

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Status |
|-----------|-------|--------|
| I. Simplicity First | One data module with plain lists; native `<dialog>` for the choice panel, radio inputs styled as bubbles; no new endpoint (catalogue and lengths ride on `/api/unlock`) | PASS |
| II. Free Tier First | No extra AI call; the topic only changes the instruction text (FR-012) | PASS |
| III. Mobile First (iPhone Safari) | `<dialog>` works in Safari 15.4+; start screen checked from 360 x 640 to 412 x 915 and in landscape (FR-017) | PASS |
| IV. Secrets Stay Secret | No new secrets; instructions stay on the server; the browser sends only an id | PASS |
| V. Testable by Design | Gherkin per story; pytest for catalogue, builder and API | PASS |

Re-check after Phase 1 design: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/004-topics-and-scenes/
├── plan.md, research.md, data-model.md, quickstart.md, tasks.md
├── contracts/
│   └── api-changes.md   # changes to /api/unlock and /api/live-token (base: 001 contracts/api.md)
└── checklists/requirements.md
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── topics.py        # NEW: catalogue (with icons), free-chat angles, resolve choice, build instruction
│   ├── config.py        # session lengths, wrap-up lead and hard-stop grace
│   ├── prompts.py       # base rules: opening line no longer fixed to "everyday topic"
│   ├── gemini.py        # create_live_token(api_key, talk_mode, system_instruction)
│   └── main.py          # unlock returns catalogue; live-token takes topic_id, returns topic
└── tests/
    ├── test_topics.py   # NEW: catalogue and instruction builder
    ├── test_api.py      # + topic_id on live-token, catalogue on unlock
    ├── test_gemini_config.py  # instruction passed into the token config
    └── conftest.py      # fake live-token creator records the instruction

frontend/
├── index.html           # + topic card, dialog#topic-sheet, length and talk-mode bubbles, #session-topic chip
├── app.js               # fill the panel from unlock, remember the topic, send topic_id and session_seconds,
│                        #   use the chosen length for the time bar, wrap-up and hard stop
└── styles.css           # card, panel, bubbles, chip (theme variables only); compact start screen
```

**Structure Decision**: keep the existing layout. Everything about topics lives in one backend
module, so adding or changing a topic is one edit (Assumptions: "changing the lists means editing
one place").

## Phase 0 and Phase 1 outputs

- [research.md](./research.md): R1 where the catalogue lives, R2 instruction building, R3 variety
  for free chat, R4 role-play prompting, R5 the picker on the start screen (revised), R6 session
  length, R7 keeping the conversation going
- [data-model.md](./data-model.md): ConversationChoice, Topic, Scene, FreeChatAngle
- [contracts/api-changes.md](./contracts/api-changes.md)
- [quickstart.md](./quickstart.md)

## Risks

| Risk | Mitigation |
|------|------------|
| The model drifts away from the topic or drops the role | short, explicit topic section at the end of the instruction; kickoff message names the choice; checked by SC-002/SC-003 in manual tests |
| Free chat still starts the same way | random angle chosen by the server (not by the model), and the instruction tells Fidgy not to open with "how was your day" unless that is the angle |
| Start screen too tall on small phones | card + bubbles instead of tall radio lists; greeting bubble hidden on short screens; checked at the sizes in SC-008 |
| A 10-minute session hits the free AI limit sooner | 3 and 5 minutes stay available; the existing 503 message explains the limit |

## Validation and delivery

- Desktop: the owner talks with Fidgy locally (one topic, one scene, free chat x 3, Surprise me).
- iPhone: after merge on Render.

## Complexity Tracking

No constitution violations - nothing to justify.

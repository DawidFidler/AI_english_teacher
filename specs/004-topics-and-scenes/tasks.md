---

description: "Task list for feature 004 - Topics and Scenes"
---

# Tasks: Topics and Scenes

**Input**: Design documents from `/specs/004-topics-and-scenes/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api-changes.md, quickstart.md

**Tests**: standard mode (not test-first). pytest tasks follow the backend code they cover
(constitution principle V). Fidgy's behaviour is validated by talking with him (quickstart.md).

**Organization**: tasks are grouped by user story so each story can be built and checked on its own.

**Note**: T028-T032 were added later on 2026-12-13 after the owner's hotel-scene test (Fidgy went
silent after a minute): FR-018 to FR-020, research R7.
T020-T027 were added on 2026-12-13 after the owner's review: session length (US5,
FR-013 to FR-015) and a friendlier start screen (FR-016, FR-017, research R5 revised). T007 and T008
built the first version with a native select; their result is replaced by T022 and T023.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependency on unfinished tasks)
- **[Story]**: the user story the task belongs to (US1-US4)

---

## Phase 1: Foundational (blocking prerequisites)

**Purpose**: the catalogue and the instruction builder every story uses

- [X] T001 Create `backend/app/topics.py` with data-model.md `Topic` (`id`, `name`, `guidance`), `Scene` (`id`, `name`, `fidgy_role`, `learner_role`, `setting`), the 8 topics and 8 scenes, `FREE_CHAT_ANGLES`, `DEFAULT_TOPIC_ID`, `catalogue()` (public entries per data-model.md "Catalogue entry") and `resolve_choice(topic_id, rng)`
- [X] T002 Add `build_partner_instruction(resolved)` to `backend/app/topics.py` (research R2, R3, R4) and change the opening line of `PARTNER_SYSTEM_INSTRUCTION` in `backend/app/prompts.py` so the topic section decides the first question
- [X] T003 Change `create_live_token` and `_live_connect_config` in `backend/app/gemini.py` to take the finished `system_instruction`
- [X] T004 Add `backend/tests/test_topics.py`: 8 topics + 8 scenes, unique ids, catalogue has no guidance text, `resolve_choice` for free_chat/surprise/topic/scene/unknown with a fixed random generator, instruction contains the base rules and the chosen section; update `backend/tests/test_gemini_config.py` for the new parameter

**Checkpoint**: catalogue and instructions are tested without the API.

---

## Phase 2: User Story 1 - Talk about a chosen topic (Priority: P1) 🎯 MVP

**Goal**: pick a topic, Fidgy talks about it, the name is shown.

**Independent Test**: spec US1.

- [X] T005 [US1] `backend/app/main.py`: `/api/unlock` returns `default_topic_id` and `topics`; `/api/live-token` accepts `topic_id`, rejects unknown ids with 422 `unknown_topic` before any token is created, builds the instruction and returns `topic` (contracts/api-changes.md); the live-token creator gets `(talk_mode, system_instruction)`
- [X] T006 [US1] Update `backend/tests/conftest.py` (fake creator records the instruction) and `backend/tests/test_api.py`: catalogue on unlock, topic passed into the instruction, default free_chat, unknown id → 422 with zero token calls, `topic` in the response
- [X] T007 [US1] `frontend/index.html` + `frontend/styles.css`: `select#topic-select` with a label and `p#topic-hint` in the start panel; `#session-topic` chip on the session screen (theme variables only)
- [X] T008 [US1] `frontend/app.js`: fill the select from the unlock response (optgroups Talk / Topics / Role-plays), send `topic_id` with the live-token request, show `topic.name` in `#session-topic`
- [ ] T009 [US1] Owner validation: quickstart step 3 on desktop; iPhone after merge

---

## Phase 3: User Story 2 - Practise a real-life scene (Priority: P2)

**Goal**: Fidgy sets the scene, plays his role, helps and returns.

**Independent Test**: spec US2.

- [X] T010 [US2] `frontend/app.js`: show the scene's roles in `#topic-hint` when a scene is selected (empty otherwise)
- [ ] T011 [US2] Owner validation: quickstart step 4 on desktop; iPhone after merge

---

## Phase 4: User Story 3 - Varied free chat and "Surprise me" (Priority: P3)

**Goal**: different free-chat openings; Surprise me announced and shown.

**Independent Test**: spec US3.

- [X] T012 [US3] Check that the free-chat and surprise sections in `backend/app/topics.py` tell Fidgy to start from the angle / announce the choice; covered by tests in T004
- [ ] T013 [US3] Owner validation: quickstart step 5 on desktop; iPhone after merge

---

## Phase 5: User Story 4 - The app remembers my choice (Priority: P4)

**Goal**: the last choice is preselected.

**Independent Test**: spec US4.

- [X] T014 [US4] `frontend/app.js`: save the chosen id to `localStorage` (`TOPIC_STORAGE_KEY`) on Start; preselect it when it is in the catalogue, else `default_topic_id`; storage errors never block the app
- [ ] T015 [US4] Owner validation: quickstart step 6

---

## Phase 6: User Story 5 - Choose how long to talk (Priority: P5)

**Goal**: 3 / 5 / 10 min bubbles, 5 by default; the session follows the chosen length.

**Independent Test**: spec US5.

- [X] T020 [US5] `backend/app/config.py`: `SESSION_LENGTHS_SECONDS`, `WRAP_UP_LEAD_SECONDS`, `HARD_STOP_GRACE_SECONDS` and `session_timing(seconds)` (data-model.md `SessionLength`); keep `SESSION_SECONDS`, `WRAP_UP_AT_SECONDS`, `HARD_STOP_SECONDS` as the default's values
- [X] T021 [US5] `backend/app/main.py` + `backend/app/topics.py` + `backend/app/prompts.py`: unlock returns `session_lengths`; live-token accepts `session_seconds`, rejects unknown values with 422 `unknown_length` before any token, adds the length to Fidgy's instruction and returns `session_seconds`; prompt no longer says "about 5 minutes"; tests in `backend/tests/test_api.py` and `backend/tests/test_topics.py`

---

## Phase 7: Friendlier start screen (FR-016, FR-017)

- [X] T022 [US1] `backend/app/topics.py`: `icon` (one emoji) for every entry in the catalogue and in `public_topic` (data-model.md "Catalogue entry")
- [X] T023 [US1] `frontend/index.html` + `frontend/styles.css`: replace the select with `button#topic-card` and `dialog#topic-sheet` (bubbles in three groups); talk mode and length as bubble radio groups; one-line talk-mode explanation; greeting bubble hidden below 700 px height; theme variables only (research R5 revised)
- [X] T024 [US1] `frontend/app.js`: build the sheet from the unlock response, select a bubble → update the card and close; keep remembering the topic; read the selected length and talk mode; send `session_seconds`; run the time bar, wrap-up and hard stop from the session's own timing
- [X] T025 Layout check without scrolling at 360 x 640, 375 x 667, 390 x 844, 412 x 915 and 812 x 375 with a scene selected (SC-008); sheet open and closed; no console errors - all five sizes: no scrolling, Start fully visible; 83 tests pass
- [ ] T026 [US5] Owner validation: quickstart step 7 (a 3-minute session) on desktop; iPhone after merge
- [X] T027 Update learning note `docs/learning/12-feature-004.md` with the change after review

---

## Phase 8: Fidgy keeps the conversation going (FR-018 to FR-020)

- [X] T028 [US2] `backend/app/prompts.py`: base rules - lead for the whole session, end every turn with a question, no goodbye before the wrap-up message, continue with a next part when a subject runs out; add `NUDGE_MESSAGE` (research R7)
- [X] T029 [US2] `backend/app/topics.py`: `steps` for all 8 scenes (data-model.md `Scene.steps`) and the scene/topic/free-chat sections use them ("work through the steps; after the last, invent a related situation")
- [X] T030 [US2] `backend/app/gemini.py`: return `nudge_message` from `create_live_token` (contracts/api-changes.md); `backend/tests/conftest.py` fake returns it
- [X] T031 [US2] `frontend/app.js`: track the last activity and send `nudge_message` after `NUDGE_AFTER_SECONDS` of silence during an active session (not wrapping up, not while the user holds the turn)
- [ ] T032 [US2] Tests in `backend/tests/test_topics.py` and `backend/tests/test_gemini_config.py`: keep-going rules in every instruction, every scene has 5-6 steps and they appear in its instruction, the nudge message is returned; owner validation SC-009 (3-minute hotel scene) - tests done (94 passed); the owner's check is still open

---

## Phase 9: Polish & Cross-Cutting Concerns

- [X] T016 Layout check of the start screen at 375 x 812 and in landscape; no console errors - the start ring was made smaller (`#view-start .ring`) and the greeting bubble is hidden in landscape so the picker fits without scrolling
- [X] T017 Update `specs/001-voice-conversation-practice/contracts/api.md` with a pointer to `contracts/api-changes.md`; README "How it works" mentions topics and scenes
- [X] T018 Tick the confirmed feature 003 validation tasks in `specs/003-installable-app/tasks.md`
- [X] T019 Learning note `docs/learning/12-feature-004.md` and the index in `docs/learning/README.md`

---

## Dependencies & Execution Order

- Phase 1 (T001-T004) → US1 (T005-T009) → US2, US3, US4 (any order) → Polish.
- Owner validations need a real Gemini key, so they are done by the owner.

## Parallel Opportunities

- T007 (HTML/CSS) can be done while T005/T006 (backend) are in progress.

## Implementation Strategy

MVP = US1 (topics). US2-US4 add small pieces on top of the same catalogue and ship in the same
pull request.

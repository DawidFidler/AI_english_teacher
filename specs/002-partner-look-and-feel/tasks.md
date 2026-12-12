---

description: "Task list for feature 002 - Partner Look and Feel"
---

# Tasks: Partner Look and Feel

**Input**: Design documents from `/specs/002-partner-look-and-feel/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/ui.md, quickstart.md

**Tests**: standard mode (not test-first). pytest tasks follow the backend changes they cover
(constitution principle V). Frontend behaviour is validated manually with the Gherkin scenarios.

**Organization**: tasks are grouped by user story so each story can be built and checked on its own.

**Note**: task IDs follow creation order; T024 was moved into US1 by `/speckit-analyze` (finding F1) and kept its ID.
T027 was added after the owner's first test (FR-020) and placed before T012.
T003, T004, T006, T009 and T024 were reworded after the owner's review replaced the SVG drawing with
generated frames (research R5, revised).
T028-T033 were added after the owner reviewed a proof of concept with a larger Fidgy (FR-021 to FR-024, research R7).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependency on unfinished tasks)
- **[Story]**: the user story the task belongs to (US1-US4)

---

## Phase 1: Setup

**Purpose**: the two new frontend files, so look and colours have their "one place" from the start

- [X] T001 [P] Create `frontend/theme.css` with all colour variables from research.md R4 (data-model.md `Theme.--color-*`); link it in `frontend/index.html` before `styles.css`
- [X] T002 [P] Create `frontend/avatar.js` module skeleton exporting `mountAvatar(slot, { greeting })` with the handle API from contracts/ui.md (`setState`, `attachAudio`, `userTurnEnded`, `destroy`) as no-ops for now

---

## Phase 2: Foundational (blocking prerequisites)

**Purpose**: Fidgy's drawing and the mount mechanism - needed by US1 and US2. Review point for the owner.

- [X] T003 Build Fidgy from the owner's generated frames (revised R5): optimise them into `frontend/img/fidgy/` (640 px JPEG, overlay crops for eyes and mouth, originals in gitignored `fidgy-originals/`) and put the image layers from contracts/ui.md into `<template id="fidgy-template">` in `frontend/index.html` (data-model.md `PartnerCharacter.look`, FR-001, FR-005)
- [X] T004 Implement `mountAvatar()` in `frontend/avatar.js`: clone the template into a slot, set `data-state="idle"` and `data-greeting`; add the `#start-avatar` and `#session-avatar` slots with a `.partner-name` caption "Fidgy" to `frontend/index.html` per contracts/ui.md
- [X] T005 Mount the avatar with `greeting: true` on the start view in `frontend/app.js` (static for now) - **owner review of Fidgy's look before continuing**

**Checkpoint**: Fidgy is visible on the start screen; the owner approves or asks for drawing changes

---

## Phase 3: User Story 1 - See a living partner during the conversation (Priority: P1) 🎯 MVP

**Goal**: Fidgy is visible during the session and looks alive: blinks, sways, mouth follows his voice, listens, thinks

**Independent Test**: start a session and check the US1 Gherkin scenarios (blink within 10 s, mouth only while his voice is heard, closes within 0.5 s, listening look while you talk, thinking look before he replies)

- [X] T006 [P] [US1] Add CSS keyframes and state styles in `frontend/styles.css`: layer visibility by `data-eyes`, `data-mouth`, `data-wave`; idle sway and breathe, listening lean, thinking head tilt, waiting pose on the image stack; switch them by `data-state` (data-model.md `PartnerState.state`, research R5); blink cycle at most 6 s (FR-002); animate only `transform` and `opacity` (research R6)
- [X] T007 [US1] Add `@media (prefers-reduced-motion: reduce)` rules in `frontend/styles.css` that stop sway, breathe and wave but keep blink and the mouth (FR-013, research R6)
- [X] T008 [P] [US1] In `frontend/audio.js` add `outputAnalyser` (an `AnalyserNode` between every playback buffer source and the destination) and `micLevel` (RMS of each captured frame) per contracts/ui.md `AudioEngine` additions (research R2)
- [X] T009 [US1] Implement the mouth in `frontend/avatar.js`: one `requestAnimationFrame` loop reading `outputAnalyser`, RMS with fast attack / slow release smoothing, `MOUTH_OPEN_THRESHOLD` and `MOUTH_GAIN` constants, maps the level to `data-mouth` closed / half / open (data-model.md `PartnerState.mouthOpen`); loop runs only while an avatar is visible and stops in `destroy()` (FR-003, FR-012, research R6)
- [X] T010 [US1] Implement the state machine in `frontend/avatar.js` per data-model.md transitions: `speaking` from `audio.isPlaying()` with priority, `listening` from `micLevel` above `LISTEN_LEVEL` (data-model.md `PartnerState.lastUserVoiceAt`), `thinking` after `userTurnEnded()` with `THINKING_TIMEOUT_MS` fallback (data-model.md `PartnerState.thinkingSince`), `waiting` while connecting (FR-002, FR-004, FR-014, research R3)
- [X] T011 [US1] Wire the session in `frontend/app.js`: mount the avatar in `#session-avatar` in `waiting`, `attachAudio()` after the microphone starts, `idle` when connected, call `userTurnEnded()` on user transcription (automatic mode) and on "Done" (button mode), set `listening` between "Speak" and "Done" in button mode, `destroy()` when the session ends for any reason, including End, time limit, connection error and leaving the page
- [X] T024 [US1] Make the start greeting animated in `frontend/app.js` and `frontend/styles.css`: idle movements, blink (timer in `avatar.js`, cycle at most 6 s) and the wave loop (`wave-1`/`wave-2` frames) on the start screen, no sound before Start (data-model.md `PartnerState.greeting`, FR-016)
- [X] T027 [US1] Add Fidgy to the passcode screen: `#passcode-avatar` slot and a `.speech-bubble` ("Hi, I'm Fidgy! Enter the passcode and let's talk in English.") in `frontend/index.html`, bubble styles in `frontend/styles.css`, mount with `greeting: true` in `frontend/app.js`; show the start screen invitation in the same bubble (data-model.md `PartnerState.greeting`, FR-020)
- [X] T012 [US1] Validate all User Story 1 Gherkin scenarios in `specs/002-partner-look-and-feel/spec.md` on desktop and on the iPhone, including interrupting Fidgy (mouth stops with his voice) and SC-001, SC-002 - desktop validated by the owner 2026-12-12; iPhone after merge (plan.md "Validation and delivery")

**Checkpoint**: a living Fidgy in the session - US1 complete

---

## Phase 4: User Story 2 - Talk with "Fidgy" in a male voice (Priority: P2)

**Goal**: the partner is called Fidgy, has a male voice, and the transcript uses his name

**Independent Test**: start a session; he introduces himself as Fidgy in a male voice and answers "Fidgy" when asked; the transcript shows "Fidgy"

- [X] T013 [P] [US2] Rename the partner from Alex to Fidgy in `PARTNER_SYSTEM_INSTRUCTION` in `backend/app/prompts.py`: introduces himself as Fidgy in the greeting and gives this name when asked (data-model.md `PartnerCharacter.name`, FR-006)
- [X] T014 [P] [US2] Set `LIVE_VOICE = "Puck"` in `backend/app/config.py` with a comment on the fallback order Fenrir, Orus (data-model.md `PartnerCharacter.voice`, research R1) - later changed to `"Orus"` by the owner after listening (research R1)
- [X] T015 [US2] Extend `backend/tests/test_gemini_config.py`: the token config contains `speech_config` with the `LIVE_VOICE` voice name for both talk modes and is still valid for `types.LiveConnectConfig`; the partner instruction contains "Fidgy" and no longer "Alex"
- [X] T016 [P] [US2] Label partner turns "Fidgy" instead of "Partner" in `renderTranscript()` in `frontend/app.js` (FR-015)
- [X] T017 [US2] Validate all User Story 2 Gherkin scenarios in `specs/002-partner-look-and-feel/spec.md` on desktop and iPhone; if `Puck` is refused or sounds wrong, switch to the next fallback voice and note it in research.md R1 (SC-003) - desktop validated by the owner 2026-12-12; iPhone after merge

**Checkpoint**: Fidgy has his name and voice - US2 complete

---

## Phase 5: User Story 3 - See time as a calm time bar (Priority: P3)

**Goal**: a shrinking bar instead of countdown digits; wrap-up and end unchanged

**Independent Test**: full at the start, about half at the middle, changes look at wrap-up, empty at the end, no numbers

- [X] T018 [P] [US3] Replace `#session-timer` with `#time-bar` / `#time-bar-fill` (progressbar role and aria attributes per contracts/ui.md) in `frontend/index.html`, with bar styles and a `.wrapping-up` look in `frontend/styles.css` (FR-009, FR-010)
- [X] T019 [US3] Change `updateTimer()` in `frontend/app.js` to set the bar width and `aria-valuenow` from data-model.md `TimeIndicator.remainingShare` and the wrap-up look from `TimeIndicator.wrappingUp`; keep the wrap-up and hard-stop logic unchanged (FR-011)
- [X] T020 [US3] Validate all User Story 3 Gherkin scenarios in `specs/002-partner-look-and-feel/spec.md` on desktop and iPhone (SC-004) - desktop validated by the owner 2026-12-12; iPhone after merge

**Checkpoint**: calm time bar - US3 complete

---

## Phase 6: User Story 4 - Enjoy a colourful, friendly app (Priority: P4)

**Goal**: every screen in the playful violet style, readable, consistent

**Independent Test**: no plain white screen; all screens share the style; text readable; mistakes still red/green

- [X] T021 [US4] Restyle `frontend/styles.css` to use only `theme.css` variables for colours: violet background on every view, white cards, primary/accent buttons, End in danger colour, feedback "You said"/"Better" in danger/success colours; no hard-coded colours left (FR-017, FR-019)
- [X] T022 [US4] Check text contrast of every text/background pair actually used in `frontend/styles.css` against research.md R4 (≥ 4.5:1) and fix any pair below it (FR-018)
- [X] T023 [US4] Validate all User Story 4 Gherkin scenarios in `specs/002-partner-look-and-feel/spec.md` on desktop and iPhone, going through passcode, start, session and feedback screens (SC-006) - desktop validated by the owner 2026-12-12; iPhone after merge

**Checkpoint**: all four stories work

---

## Phase 7: Polish & Cross-Cutting Concerns

- [X] T025 Check the layout at 375 px width and in landscape on the iPhone: avatar, time bar and End button visible without scrolling; adjust `frontend/styles.css` (spec edge case)
- [X] T026 Run `uv run python -m pytest` and the full `specs/002-partner-look-and-feel/quickstart.md` on the deployed iPhone version after merge; update `docs/learning/` with a note on this feature and tick the backlog avatar item in `docs/backlog.md` - pytest 42 passed, learning note 10 and backlog done 2026-12-12; iPhone check on Render by the owner after merge

---

## Phase 8: Larger Fidgy and lively background (FR-021 to FR-024, added after the proof of concept)

**Goal**: Fidgy is the main element of the passcode, start and session screens; no white window

**Independent Test**: the three new User Story 4 scenarios in spec.md on a 375 px phone and in landscape

- [X] T028 Rebuild Fidgy's frames at 1024 px from the originals and update the overlay positions in `#fidgy-template` in `frontend/index.html` (FR-024, research R7)
- [X] T029 Add the background layer (`.backdrop` with blobs and bubbles) to `frontend/index.html` and its styles, with reduced motion support, to `frontend/styles.css` (FR-023, contracts/ui.md)
- [X] T030 Change the passcode and start views in `frontend/index.html` to the `.stage` layout with the ring, and style it in `frontend/styles.css` (FR-021)
- [X] T031 Change the session view in `frontend/index.html` to the `.hero` layout with the bottom `.hero-panel`, and style it in `frontend/styles.css`; keep all element ids used by `frontend/app.js` (FR-022)
- [X] T032 Check at 375 px and in landscape that the passcode, start and session screens fit without scrolling and the text contrast on the frosted panel is still ≥ 4.5:1; remove `frontend/poc-big-fidgy.html` (FR-018, FR-024) - all three fit at 375x812 and 812x375; worst panel contrast 5.2:1
- [ ] T033 Owner validates the three new User Story 4 scenarios on desktop; iPhone after merge (SC-007)

---

## Dependencies & Execution Order

### Phase dependencies

- **Setup (Phase 1)**: none
- **Foundational (Phase 2)**: after Setup; blocks US1
- **US1 (Phase 3)**: after Foundational
- **US2 (Phase 4)**: independent of US1 for backend tasks T013-T015 (can start any time); T016 is independent too
- **US3 (Phase 5)**: independent of the avatar - can start after Setup
- **US4 (Phase 6)**: after Setup (needs `theme.css`); best done after US1-US3 so all new elements get styled
- **Polish (Phase 7)**: after the stories it touches

### Within stories

- US1: T006 and T008 in parallel, T007 after T006 → T009 → T010 → T011 → T024 → T027 → T012
- US2: T013, T014, T016 in parallel → T015 → T017
- US3: T018 → T019 → T020
- US4: T021 → T022 → T023

### Parallel opportunities

- T001 and T002 (different new files)
- T006 and T008 (`styles.css` and `audio.js`); T007 follows T006 (same file)
- T013, T014, T016 (three different files)
- US3 (T018-T019) alongside US1 (different parts of `index.html`/`app.js` - coordinate edits)

## Implementation Strategy

### MVP first

1. Phase 1 + Phase 2 → owner reviews Fidgy's drawing (T005)
2. Phase 3 (US1) → a living avatar in the session → validate (T012)
3. Then US2 (small, mostly backend), US3 (small), US4 (styling), Polish

### Delivery

All work stays on branch `feature/002-partner-look-and-feel`; one pull request to `main` when
the feature is validated (owner merges on GitHub; Render deploys on merge).

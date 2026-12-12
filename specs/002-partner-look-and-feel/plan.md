# Implementation Plan: Partner Look and Feel

**Branch**: `feature/002-partner-look-and-feel` | **Date**: 2026-12-12 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Give the conversation partner a face and a name, and give the whole app a colourful style.
Fidgy is a set of pre-rendered frames in a stylised 3D animated-film look (base, blink, mouth,
thinking, listening, wave), layered and animated with CSS and JavaScript; the mouth opens with the
loudness of the partner's voice measured by a Web Audio analyser on the playback path. The
avatar's state (waiting, idle, listening, thinking, speaking) is derived from events the app
already has. The partner prompt uses the name "Fidgy" and the Live token locks a male prebuilt
voice. The countdown digits become a shrinking time bar. A "playful violet" theme is defined as
CSS custom properties in one file. No new dependencies, no paid services, no backend endpoints.

## Technical Context

**Language/Version**: Python 3.13 (Render) / 3.15 (local) backend; plain JavaScript (ES modules),
HTML and CSS frontend - unchanged from feature 001; Fidgy as JPEG frames

**Primary Dependencies**: unchanged - FastAPI, Uvicorn, google-genai 3.9.0 (server);
`@google/genai` 3.9.0 from CDN (browser). Web Audio `AnalyserNode` and CSS animations are
built into the browser.

**Storage**: N/A (nothing stored)

**Testing**: pytest for backend changes (prompt name, voice in the token config); manual
validation of the Gherkin scenarios on desktop and iPhone (quickstart.md)

**Target Platform**: iPhone Safari (primary), desktop Chrome/Edge (development)

**Project Type**: web application (existing `backend/` + `frontend/`)

**Performance Goals**: animations at the display's frame rate without stealing time from audio;
mouth reacts within about 100 ms of the voice (FR-003 asks for closing within 0.5 s)

**Constraints**: zero cost; audio playback must never stutter because of the avatar (SC-002);
honour `prefers-reduced-motion` (FR-013); text contrast at least WCAG AA 4.5:1 (FR-018)

**Scale/Scope**: one user; 4 screens restyled; 8 avatar frames (156 KB); 2 backend constants changed

## Central configuration (tunable values)

| Name | Where | Value | Source |
|------|-------|-------|--------|
| `LIVE_VOICE` | `backend/app/config.py` | `"Orus"` (male, owner's choice by ear) | FR-008, research R1 |
| Partner name | `backend/app/prompts.py` | `Fidgy` | FR-006 |
| Theme colours | `frontend/theme.css` (`--color-*`) | playful violet, see research R4 | FR-017 to FR-019 |
| Fidgy's look | frames in `frontend/img/fidgy/` + layer positions in `#fidgy-template` (`index.html`) | 3D-film style, see spec Assumptions | FR-005, research R5 |
| `MOUTH_OPEN_THRESHOLD`, `MOUTH_GAIN` | `frontend/avatar.js` | tuned by ear | FR-003, research R2 |
| `LISTEN_LEVEL`, `THINKING_TIMEOUT_MS` | `frontend/avatar.js` | tuned by test | FR-004, FR-014, research R3 |

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Status |
|-----------|-------|--------|
| I. Simplicity First | No framework, no animation library, no new dependency; 8 image frames, one small `avatar.js`, one `theme.css` | PASS |
| II. Free Tier First | Frames from a free image generator + CSS; Gemini prebuilt voice costs nothing extra; paid avatar services rejected (research R5) | PASS |
| III. Mobile First (iPhone Safari) | CSS transforms/opacity only (GPU-friendly), analyser on the existing AudioContext, reduced-motion respected, layout checked at 375 px | PASS |
| IV. Secrets Stay Secret | No new secrets; voice and name are not secret | PASS |
| V. Testable by Design | Every story has Gherkin scenarios; pytest for prompt and token config; contrast ratios computed and recorded | PASS |

Re-check after Phase 1 design: PASS (no change - design added no dependency or service).

## Project Structure

### Documentation (this feature)

```text
specs/002-partner-look-and-feel/
├── plan.md              # This file
├── research.md          # Phase 0 decisions R1-R6
├── data-model.md        # Partner character, partner state machine, time indicator, theme
├── quickstart.md        # How to validate the feature
├── contracts/
│   └── ui.md            # DOM ids, data-state values, CSS variables the code relies on
├── checklists/
│   └── requirements.md  # Spec quality checklist
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── config.py        # LIVE_VOICE = "Puck"
│   └── prompts.py       # partner named Fidgy
└── tests/
    └── test_gemini_config.py   # + voice locked in token config, prompt uses Fidgy

frontend/
├── img/fidgy/           # NEW: Fidgy's frames and overlay crops (research R5)
├── index.html           # + <template id="fidgy-template"> (image layers), avatar slots on start
│                        #   and session views, time bar instead of the timer
├── theme.css            # NEW: all colours (one place)
├── styles.css           # layout and components, colours only via theme variables
├── avatar.js            # NEW: mounts the image layers, partner state machine, mouth from loudness
├── audio.js             # + AnalyserNode on the playback path, microphone level
└── app.js               # + drives avatar state, time bar, "Fidgy" label in transcript
```

**Structure Decision**: keep the feature 001 web-application layout (`backend/` + `frontend/`).
New code goes into two new frontend files: `theme.css` (everything about colours, FR-005 and
FR-019) and `avatar.js` (everything about Fidgy's behaviour), so the look and the behaviour each
live in one place.

## Phase 0 and Phase 1 outputs

- [research.md](./research.md): R1 voice, R2 mouth from loudness, R3 partner state signals,
  R4 colour palette and contrast, R5 avatar technique, R6 reduced motion and performance,
  R7 large Fidgy layouts and lively background (added after the owner's proof-of-concept review)
- [data-model.md](./data-model.md): PartnerCharacter, PartnerState (state machine),
  TimeIndicator, Theme
- [contracts/ui.md](./contracts/ui.md): the frontend contract between HTML, CSS and JS
- [quickstart.md](./quickstart.md): validation steps

## Risks

| Risk | Mitigation |
|------|------------|
| `Puck` is not available for `gemini-4-live` or sounds wrong | voice is one config value; fallback order `Puck` → `Fenrir` → `Orus` (R1); token creation fails fast with 503 and a log line |
| Mouth movement lags or flickers on iPhone | analyser read once per animation frame, smoothed; thresholds in `avatar.js` constants (R2) |
| Generated frames do not line up (avatar flickers) | only small overlay crops change, the base stays; the owner regenerates a frame if a crop shows a seam (research R5) |
| "Thinking" never ends if the reply never comes | `THINKING_TIMEOUT_MS` falls back to idle (R3) |

## Validation and delivery

- Before the pull request: the owner validates every story locally on desktop
  (`http://localhost:8000`).
- iPhone validation happens **after merge** on the Render service, which deploys only `main`.
  Problems found there are fixed in a follow-up pull request.
- Decision from `/speckit-analyze` (finding G1): no separate preview service for feature
  branches - accepted by the owner to keep hosting simple (principle I).

## Complexity Tracking

No constitution violations - nothing to justify.

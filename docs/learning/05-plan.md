# 05 - Plan

**Command:** `/speckit-plan <technical direction, optional>`
**Output:** in `specs/NNN-name/`: `plan.md`, `research.md`, `data-model.md`, `contracts/`,
`quickstart.md`
**How often:** once per feature, after the spec is approved.

## What it is

The spec said **WHAT** and **WHY**. The plan says **HOW**: technology, architecture, file layout,
interfaces. This is the first place where names like Gemini, FastAPI or Render appear.

Tester analogy: the spec is the requirements; the plan is the technical design you read to know
*what exactly to test and through which interfaces* (endpoints, status codes, states).

## What you type after the command

Optional technical preferences - e.g. "Python backend, plain JavaScript frontend, free hosting".
Without them the AI chooses itself, still within the constitution.

## The phases

| Phase | File | What it contains |
|-------|------|------------------|
| Setup | `plan.md` (from template) | script `setup_plan.py` copies the plan template |
| Technical Context | `plan.md` | language, dependencies, platform, constraints; unknowns marked NEEDS CLARIFICATION |
| **Constitution Check (gate)** | `plan.md` | each principle → PASS / FAIL. A FAIL must be justified in "Complexity Tracking" or the design changes |
| Phase 0: Research | `research.md` | every open question → **Decision / Rationale / Alternatives considered** |
| Phase 1: Design | `data-model.md` | entities, fields, validation rules, state transitions |
| | `contracts/` | interfaces the system exposes (for us: the HTTP API) |
| | `quickstart.md` | how to run, test, deploy and validate the feature |
| Re-check | `plan.md` | constitution check again after the design |

`tasks.md` is **not** created here - that is the next command.

## What we decided for feature 001 (short)

- **Voice**: Gemini Live `gemini-4-live` (free tier) - speech-to-speech, the browser connects
  directly.
- **Key safety**: backend creates a one-use **ephemeral token**; the API key never leaves the
  server.
- **Feedback**: transcript + the user's recorded audio → Gemini Flash → JSON with EN + PL text.
- **Backend**: FastAPI (Python), also serves the frontend → one service, one URL.
- **Frontend**: plain HTML/CSS/JS, no framework, no build step.
- **Hosting**: Render free tier (HTTPS, sleeps when idle).
- **Config**: all tunable numbers (5 min, 5 attempts, 5 min lock-out, model IDs) in
  `backend/app/config.py`.

## Why the research format matters

"Decision / Rationale / Alternatives considered" is a lightweight **Architecture Decision
Record (ADR)**. Months later you can see *why* something was chosen and what was rejected -
for example why not OpenAI Realtime (no free tier). This stops the same discussion from
happening again.

## Good to know

- Facts like model names and free-tier limits change fast. Research should check official docs
  and keep such values in config, not scattered in code.
- The contract (`contracts/api.md`) is a gift for testers: every endpoint, status code and
  error body is listed - ready-made input for API tests.
- If the spec changes after the plan exists, update the plan too (see note 04: spec drift).

# 07 - Implement

**Command:** `/speckit-implement <optional scope>`
**Output:** the actual code; ticked tasks (`[X]`) in `tasks.md`
**How often:** per feature, often in parts (e.g. MVP first).

## What it does

1. Runs `check_prerequisites.py` to find the current feature.
2. **Checklist gate**: if any checklist in `checklists/` has unchecked items, it stops and asks.
3. Reads tasks, plan, data model, contracts, research, constitution, quickstart.
4. Verifies ignore files (`.gitignore`) for the chosen technologies.
5. Works through tasks phase by phase, in order, and ticks each finished task `[X]`.

You can limit the scope - we ran it for **Phase 1-3 only (MVP, T001-T025)**.

## What happened in our MVP run

| Phase | Result |
|-------|--------|
| Setup | folders, requirements, `.env.example`, `.venv` with uv |
| Foundational | config, passcode + access tokens, FastAPI app, 4-view frontend, 10 tests |
| US1 backend | partner prompt, ephemeral Live token, `/api/live-token`, 4 more tests (14 total) |
| US1 frontend | microphone → 16 kHz PCM, playback queue, Gemini Live connection, timer, wrap-up, End, errors |
| T024, T025 | left for the owner: need a real API key, a microphone and an iPhone |

## Things the AI checked instead of guessing

- Real method names in the installed `google-genai` package (`auth_tokens.create`, config fields).
- The pinned JS SDK source: found that ephemeral tokens use `v1alpha` (docs said `v1beta`) →
  recorded as research R11 and made configurable.
- Ran the app locally with **dummy secrets**: wrong passcode → error, right passcode → Start,
  no microphone → friendly message, fake API key → 503 "service unavailable".

## Keeping docs in sync while coding

Implementation sometimes changes small design details. Each time, the docs were updated too:

- `contracts/api.md`: new fields in `/api/live-token` (`api_version`, kick-off and wrap-up texts).
- `quickstart.md`: `uvicorn ... --factory` start command, system Python for `.venv`.
- `research.md`: R11.

This is the "no spec drift" rule from note 04 applied during coding.

## Good to know

- Tasks that need a human (real keys, devices, accounts) should stay unticked and be handed
  over explicitly - the AI must not fake them or handle real secrets.
- Code quality still matters with AI: one "clever" construct (a lazy module `__getattr__`) was
  replaced by the simpler `--factory` option because Constitution I asks for plain code.

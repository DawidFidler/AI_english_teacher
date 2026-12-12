# 08 - Changing a feature that is still in progress

**Situation:** after the first real conversation (feature 001, MVP done) the partner replied
during short thinking pauses. Feature 001 is not finished yet (US2, US3 open), so the fix is a
**change inside feature 001**, not a new feature (see note 04).

## The flow we used

| Step | File | What changed |
|------|------|--------------|
| 1. Spec (WHAT) | `spec.md` | FR-018 to FR-020, SC-008, 6 new Gherkin scenarios, a Clarifications entry explaining *why* |
| 2. Plan (HOW) | `research.md` R12, `plan.md`, `data-model.md`, `contracts/api.md` | decision: patient voice detection + button mode; new config values, new fields, new request body |
| 3. Tasks | `tasks.md` Phase 3b | T041-T047; IDs continue after T040 so existing IDs stay stable |
| 4. Code | backend + frontend | implemented, tests added (14 → 20) |
| 5. Validate | T047 | manual check by the owner |

No `/speckit-specify` re-run - that would regenerate the spec from scratch. The existing documents
were edited, and `/speckit-converge` could be used to find missing tasks automatically.

## Things worth noticing

- The spec stays technology-free: "the partner does not reply during a pause shorter than about
  2 seconds". The technical words (VAD, `silence_duration_ms`) appear only in research/plan.
- Numbers like 2 seconds are "targets" in the spec and **values in config** in the code, so
  tuning them later is a one-line change, not a spec change.
- A Gherkin scenario should test one behaviour: one When, one Then block. A scenario with two
  When/Then pairs was split in two.
- Ideas that are *not* taken into work now go to `docs/backlog.md` (a local file, not in git), so nothing gets lost and
  nothing sneaks into the current feature without a spec change.

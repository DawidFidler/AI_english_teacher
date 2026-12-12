# 06 - Tasks

**Command:** `/speckit-tasks <optional hints>`
**Output:** `specs/NNN-name/tasks.md`
**How often:** once per feature, after the plan is approved.

## What it is

`tasks.md` turns the plan into a **numbered, ordered to-do list**. Each task is small and
names the exact file it touches, so `/speckit-implement` (or a person) can do them one by one.

Tester analogy: a test plan broken into test cases - each with an ID, a clear action and an
expected result.

## Task format

```text
- [ ] T016 [US1] Add POST /api/live-token to backend/app/main.py ...
  │     │    │      └ description + exact file path
  │     │    └ user story label (US1, US2...) - only in story phases
  │     └ task ID in execution order
  └ checkbox - implement ticks it: [x]
```

- `[P]` = can run **in parallel** with other `[P]` tasks (different files, no dependencies).

## Phases

| Phase | Purpose | Our feature |
|-------|---------|-------------|
| 1 Setup | skeleton, dependencies | folders, requirements, `.env.example` |
| 2 Foundational | blocks everything else | config, passcode gate, app shell, 4 views |
| 3+ One per user story | each story is a complete, testable slice | US1 conversation, US2 feedback, US3 lock-out |
| Last: Polish | cross-cutting | README, security check, acceptance record |

Each phase ends with a **Checkpoint** - a moment to stop and validate before moving on.

## Our numbers (feature 001)

- 40 tasks: Setup 4, Foundational 9, US1 12, US2 7, US3 5, Polish 3
- 10 tasks marked `[P]`
- **MVP = Phase 1 + 2 + 3 (US1)**: talking already works, feedback comes next

## Decisions worth noticing

- **Standard mode, not test-first**: pytest tasks come *after* the code they test, inside the
  same story (e.g. T016 endpoint → T017 tests). With TDD they would come *before* and must fail
  first. Spec Kit switches to that order when the constitution, spec or user asks for TDD -
  this is where a tester can write automated acceptance tests before implementation.
- **Passcode gate moved to Foundational**: US3 is priority P3, but every AI call needs the
  passcode (Constitution IV), so the basic gate is built first; US3 only adds the lock-out.
  Priorities in the spec are about *value*, task order is about *dependencies*.
- **Early iPhone test (T025)** is a task on its own, right after US1 works on desktop - the
  biggest risk from the plan becomes an explicit step.

## Good to know

- Tasks cite design docs (e.g. `data-model.md AccessGuard.locked_until`) instead of copying
  rules - one source of truth.
- Generating tasks is a good moment to catch inconsistencies: here a field used in a task was
  missing from the API contract, so the contract was updated.
- Next optional step: `/speckit-analyze` checks spec ↔ plan ↔ tasks ↔ constitution for gaps
  before any code is written.

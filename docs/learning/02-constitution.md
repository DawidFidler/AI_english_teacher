# 02 - Constitution

**Command:** `/speckit-constitution <your principles>`
**Output:** `.specify/memory/constitution.md`
**How often:** once at the start, then only when the rules change.

## What it is

The constitution is the **set of non-negotiable rules for the whole project**. It says nothing
about a specific feature and nothing about technology - it says what every feature and every
plan must respect.

Tester analogy: it is like a project-wide **Definition of Done** or quality policy.

## Why it matters

Every later command reads it:

- `/speckit-plan` must include a "Constitution Check" - the plan is compared against each
  principle. If the AI proposes a paid API or a heavy framework, the plan must reject it or
  justify it.
- `/speckit-analyze` reports any conflict with the constitution as a critical issue.

So the constitution is a **guardrail**: it stops the project from growing in directions you did
not want, even when the AI would happily build more.

## What the command did

1. Ran `.specify/scripts/python/resolve_template.py` to get the constitution template.
2. Replaced every `[PLACEHOLDER]` with project-specific text.
3. Wrote the file and added a **Sync Impact Report** (an HTML comment at the top describing
   what changed; remove it before committing).
4. Checked that no placeholders were left.

## Our constitution (v1.0.0) in short

| # | Principle | Rule in one line |
|---|-----------|------------------|
| I | Simplicity First (MVP) | Smallest thing that works; no new dependency without a clear need |
| II | Free Tier First | Zero cost; paid services only by an explicit, recorded decision |
| III | Mobile First (iPhone Safari) | iPhone Safari is the target, desktop browser for dev testing, audio after a tap, HTTPS when deployed |
| IV | Secrets Stay Secret | API keys never in frontend code or git; use `.env` + server side |
| V | Testable by Design | Every spec has manual acceptance criteria; backend logic has pytest tests |

Plus: everything in English; technology is chosen in the plan, not in the constitution.

## Versioning

The constitution uses semantic versioning:

- **MAJOR** (2.0.0): a principle removed or redefined
- **MINOR** (1.1.0): a new principle or section
- **PATCH** (1.0.1): wording fixes

## Writing good principles

- Use **MUST / MUST NOT** for hard rules - vague words ("should try to") cannot be checked.
- Each principle should be **testable**: you can look at a plan and say "passes" or "fails".
- Keep it short. A long constitution is not read, even by an AI.

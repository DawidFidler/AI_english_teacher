# 04 - Specify

**Command:** `/speckit-specify <feature description in plain words>`
**Output:** `specs/NNN-short-name/spec.md` + `specs/NNN-short-name/checklists/requirements.md`
**How often:** once per feature.

## What it is

The spec describes **WHAT** the feature does and **WHY** - from the user's point of view.
It must **not** mention technology (no languages, frameworks, APIs). Technology comes later in
`/speckit-plan`.

Tester analogy: the spec is the requirements document with user stories and acceptance
criteria - the thing you would normally write test cases from.

## What the command did

1. Picked a short name (`voice-conversation-practice`) and the next number (`001`), creating
   `specs/001-voice-conversation-practice/`.
2. Saved that path in `.specify/feature.json` so later commands (`plan`, `tasks`...) know which
   feature is "current".
3. Filled `spec-template.md` with our description.
4. Read the constitution to stay within its rules.
5. Marked unclear points as `[NEEDS CLARIFICATION: ...]` - **at most 3**, only for decisions with
   a big impact and no sensible default. Everything else became a documented **assumption**.
6. Wrote a **quality checklist** and checked the spec against it.
7. Asked the owner the open questions and wrote the answers back into the spec.

## Parts of a spec

| Section | What goes there | Our example |
|---------|-----------------|-------------|
| User Stories (P1, P2, P3) | User journeys ordered by priority; each one testable on its own | P1 conversation, P2 feedback, P3 passcode |
| Acceptance Scenarios | **Given / When / Then** - like Gherkin / BDD | "Given a session is running, When the user taps End, Then..." |
| Edge Cases | What can go wrong | mic denied, connection lost, user speaks Polish |
| Functional Requirements | `FR-001`... numbered, testable "MUST" statements | FR-006 partner must not correct during the talk |
| Key Entities | The data involved, without databases | Session, Transcript Turn, Feedback Report |
| Success Criteria | Measurable outcomes, still no technology | SC-002 reply within 2 s in 9 of 10 turns |
| Assumptions | Defaults chosen instead of asking | B1 fixed, British/American both OK |
| Clarifications | Questions asked and answers given | feedback language, passcode |

## Why priorities (P1, P2, P3) matter

Each story is an **independent slice**: if only P1 is built, the app already gives value
(speaking practice). This lets us build and test in small steps instead of all at once.

## Our clarification decisions

- **Feedback language**: simple B1 English + short Polish translation.
- **Link protection**: a personal passcode, entered once per device. Reason: the app has a
  public link, and strangers could use up the free AI quota.

## Customizing the format: template overrides

We wanted acceptance scenarios as multi-line Gherkin (Given / When / Then on separate lines)
instead of one long sentence. Where should such a rule live?

| Option | Verdict |
|--------|---------|
| Constitution | No - it holds project principles, not document formatting |
| Edit `.claude/skills/speckit-specify/SKILL.md` | No - overwritten when Spec Kit is upgraded |
| Edit `.specify/templates/spec-template.md` | No - core template, also overwritten on upgrade |
| **Add `.specify/templates/overrides/spec-template.md`** | **Yes** - the official customization point |

Spec Kit looks for templates in this order (first match wins):

1. `.specify/templates/overrides/` - **your project's own versions**
2. `.specify/presets/<id>/templates/` - installed presets
3. `.specify/extensions/<id>/templates/` - installed extensions
4. `.specify/templates/` - the core default

Our override is a copy of the core template with the Gherkin example and a short rule comment.
Every future `/speckit-specify` will follow it. Check which version is used with:

```text
python .specify/scripts/python/resolve_template.py spec-template
```

Result in the spec:

```gherkin
Scenario: User ends the session early
  Given a session is running
  When the user taps End
  Then the session ends within a few seconds
  And the app does not wait for the time limit
```

## Good to know

- A good spec is **testable**: every requirement should be checkable as pass/fail.
  If you cannot imagine a test for it, it is too vague.
- Success criteria like "reply within 2 seconds" are written from the **user's** view, not
  "API latency < 200 ms".
- `/speckit-clarify` (optional) can run after this step to find more unclear points. We already
  resolved ours during specify, so it is not required.

# 03 - Skills (`.claude/skills/`)

## What `.claude/` is

`.claude/` is the folder where Claude Code (the AI coding agent) keeps project-specific
settings and add-ons. `specify init --integration claude` put the Spec Kit commands there.

## What a skill is

A **skill is a plain Markdown file with instructions for the AI**. Each folder in
`.claude/skills/` holds one `SKILL.md` (about 170-390 lines). There is no hidden code - it is a
detailed, step-by-step procedure written in English.

Robot Framework analogy: a skill is like a **keyword**. It has a name (`/speckit-specify`) and a
procedure behind it. The difference: a keyword is executed literally by a computer; a skill is
read and executed by the AI, which applies judgment and context.

## Anatomy of a skill file

The top of every `SKILL.md` has metadata ("front matter"):

```yaml
name: "speckit-specify"
description: "Create or update the feature specification..."
argument-hint: "Describe the feature you want to specify"
user-invocable: true             # you can call it by typing /speckit-specify
disable-model-invocation: false  # the AI may also choose to use it by itself
```

Below that come the instructions, with `$ARGUMENTS` where your text is inserted.

## What happens when you type a command

1. You type `/speckit-specify Voice conversation for 5 minutes + list of mistakes`.
2. Claude Code loads `.claude/skills/speckit-specify/SKILL.md` and puts your text into
   `$ARGUMENTS`.
3. The AI reads the instructions, e.g. "run the script that creates `specs/001-...`, fill in
   `spec-template.md`, do not mention technology, mark unclear points, validate quality".
4. The AI follows them: runs scripts from `.specify/scripts/`, uses templates from
   `.specify/templates/`, respects the constitution.
5. The result is a Markdown file that **you** read and approve.

Skills are loaded when a session starts. If `/speckit-...` does not appear after typing `/`,
start a new session in the project folder.

## Why this is useful

Without Spec Kit, "coding with AI" is: you type "build me an app" and the AI does something
different every time. Spec Kit gives a **repeatable process** - the same steps, templates and
rules - so the result depends less on how the request was phrased. That is why teams adopt it.

## All Spec Kit skills

| Skill | When | What it does |
|-------|------|--------------|
| `constitution` | once, at the start | Project rules (see note 02) |
| `specify` | per feature | **WHAT** and **WHY**: user stories, acceptance criteria. No technology. |
| `clarify` | optional, after specify | Asks up to 5 questions about unclear points and writes answers into the spec |
| `plan` | after specify | **HOW**: technology, architecture, file structure; checks the constitution |
| `checklist` | optional, after plan | Quality checklist for the requirements ("unit tests for requirements") |
| `tasks` | after plan | Splits the plan into numbered, ordered tasks |
| `analyze` | optional, after tasks | Read-only consistency check: spec ↔ plan ↔ tasks ↔ constitution |
| `implement` | at the end | Writes the code task by task and ticks tasks off in `tasks.md` |
| `converge` | after implement | Compares code with the spec and appends missing work as new tasks |

## Tester's view

`clarify`, `checklist` and `analyze` are essentially **testing the requirements before any code
exists**. A core idea of SDD: a defect found in the spec is much cheaper to fix than a defect
found in the code.

# Learning Notes

Personal notes on how this project is built with **Spec-Driven Development (SDD)**
and **GitHub Spec Kit**, written while building it. One file per step.

| # | Note | Topic |
|---|------|-------|
| 01 | [Setup](01-setup.md) | Tools installed, problems hit on Windows, how to run `specify` |
| 02 | [Constitution](02-constitution.md) | What a constitution is and what ours says |
| 03 | [Skills](03-skills.md) | What `.claude/skills/` is and how `/speckit-*` commands work |
| 04 | [Specify](04-specify.md) | Writing the feature spec: user stories, requirements, clarifications |
| 05 | [Plan](05-plan.md) | Technical plan: constitution gate, research (ADRs), data model, contracts |
| 06 | [Tasks](06-tasks.md) | Task list: format, phases, MVP, parallel tasks |
| 07 | [Implement](07-implement.md) | Running implementation, scope, keeping docs in sync |
| 08 | [Change in progress](08-change-in-progress.md) | Changing an unfinished feature the SDD way |
| 09 | [Git branches](09-git-branches.md) | Spec Kit git extension, branch per feature, pull requests |
| 10 | [Feature 002](10-feature-002.md) | Second feature on a branch: review stops, design change, stable IDs |
| 11 | [Feature 003](11-feature-003.md) | Installable app (PWA): manifest, service worker, cutting scope |
| 12 | [Feature 004](12-feature-004.md) | Topics and scenes: prompts as data, randomness in code, API contract changes |

## The big picture

```
constitution → specify → (clarify) → plan → (checklist) → tasks → (analyze) → implement
  the rules     WHAT/WHY   questions   HOW    req. tests     steps   consistency   code
```

- **Spec-Driven Development**: write down *what* and *why* first, then *how*, then the code.
  The spec is the source of truth; code is the result of the spec.
- **Spec Kit**: a toolkit from GitHub that gives an AI agent (here: Claude Code) a repeatable
  process: the same steps, the same templates, the same rules every time.

## Tip

Open any note in VS Code and press `Ctrl+Shift+V` for a rendered preview.

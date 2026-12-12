# 09 - Branch per feature and pull requests (Spec Kit git extension)

Feature 001 was built directly on `main`. Every push to `main` deploys to Render at once, so
unfinished work could reach the phone. From feature 002 on, each feature lives on its own branch
and reaches `main` only through a pull request (PR) that the owner approves on GitHub.

## What was installed

```powershell
specify extension add git
```

(On this machine run through Python, see note 01.) It added:

| File | Purpose |
|------|---------|
| `.specify/extensions/git/` | the extension: scripts, commands, `git-config.yml` |
| `.specify/extensions.yml` | **hooks**: which extension command runs before/after which Spec Kit step |
| `.claude/skills/speckit-git-*` | five new skills (feature, validate, remote, initialize, commit) |

## Hooks - how an extension plugs into the flow

Every core skill checks `.specify/extensions.yml` at its start and end (the "Pre-Execution
Checks" / "Post-Execution Hooks" sections you saw in the skills). The git extension registers:

- `before_specify` → `speckit.git.feature` (mandatory): `/speckit-specify` first creates and
  switches to a new branch, e.g. `feature/002-partner-avatar`.
- `after_*` / `before_*` → `speckit.git.commit` (optional): auto-commit after a step. Switched
  **off** in `git-config.yml` (`auto_commit.default: false`) - we commit by hand.

## Settings chosen (`.specify/extensions/git/git-config.yml`)

- `branch_numbering: sequential` - branch number = next spec number (002, 003, ...).
- `branch_prefix: "feature"` - branches are named `feature/NNN-short-name`.
- `auto_commit` - all off.

## The workflow from now on

1. `/speckit-specify ...` → new branch `feature/NNN-name` + `specs/NNN-name/spec.md`.
2. clarify → plan → tasks → implement, committing on the branch as often as useful.
3. `git push -u origin feature/NNN-name`, then open a PR on GitHub (the push prints a link).
4. The owner reviews the PR (spec, plan, tasks, code in one place) and merges it.
5. Merge to `main` → Render deploys automatically.

Small changes that are not a whole feature (like this setup) use a short branch too, e.g.
`chore/git-extension`.

## Protecting `main`

GitHub → repository **Settings → Branches** (or **Rules → Rulesets**) → add a rule for `main`:
"Require a pull request before merging". Then nobody - not even an AI assistant - can push to
`main` directly by mistake.

# 01 - Setup

## Goal

Prepare a fresh Windows machine and an empty GitHub repo for a Spec Kit project.

## What was already there

| Tool | Why we need it |
|------|----------------|
| Git | Version control |
| Python 3.15 | Spec Kit is a Python tool; later also our backend |
| VS Code | Editor |

## What we installed

| Tool | Command | What it is |
|------|---------|------------|
| **uv** | `winget install --id astral-sh.uv -e --source winget` | A fast Python package and tool manager. Spec Kit requires it. |
| **Spec Kit CLI** (`specify`) | `uv tool install --system-certs specify-cli --from git+https://github.com/github/spec-kit.git` | Command-line tool that sets up a Spec Kit project. Installed from GitHub, **not** PyPI (a package with a similar name on PyPI is unrelated). |
| VS Code extensions | `code --install-extension <id>` | Python, Pylance (Python language support), GitLens (git history), Markdown All in One |

## Problems we hit (and fixes)

### 1. `invalid peer certificate: UnknownIssuer`

Something on this machine (antivirus or proxy) intercepts HTTPS connections, so uv did not trust
the certificate of pypi.org.

**Fix:** add `--system-certs` so uv uses the Windows certificate store.

### 2. `specify.exe` blocked by Windows ("application control policy")

Windows **Smart App Control** blocks unsigned `.exe` files. The `specify.exe` launcher that uv
creates is unsigned. We did **not** turn off this security feature.

**Fix:** run Spec Kit through the signed Python interpreter instead of the `.exe`:

```powershell
$env:PYTHONPATH = "$(uv tool dir)\specify-cli\Lib\site-packages"
python -c "from specify_cli import main; import sys; sys.argv=['specify','--help']; main()"
```

Replace `'--help'` with any other `specify` arguments.

### 3. `claude not found` during `specify init`

`specify init` looks for the `claude` terminal command. We use the Claude Code **desktop app**,
which does not put `claude` on PATH, so the check was skipped with `--ignore-agent-tools`.

## Initializing the project

```text
specify init --here --force --non-interactive --ignore-agent-tools --integration claude --script py
```

| Flag | Meaning |
|------|---------|
| `--here` | Use the current folder (our cloned repo) instead of creating a new one |
| `--force` | Folder is not empty (README.md) - merge anyway |
| `--non-interactive` | No arrow-key menus (needed when an AI agent runs the command) |
| `--ignore-agent-tools` | Skip the `claude` command check (see problem 3) |
| `--integration claude` | Generate commands/skills for Claude Code |
| `--script py` | Helper scripts in Python (more reliable here than PowerShell) |

## What `init` created

```
.claude/skills/      -> the /speckit-* commands (see note 03)
.specify/
  memory/constitution.md   -> project rules (the only file here you read; see note 02)
  templates/               -> empty templates for spec, plan, tasks, checklist
  scripts/python/          -> small helpers, e.g. create the folder for a new feature
  scripts/powershell/      -> same helpers in PowerShell (unused - we chose Python)
  workflows/               -> advanced automation (unused for now)
  integrations/, *.json    -> settings ("the agent is Claude", "scripts are Python")
```

Think of `.specify/` like `.git/`: needed, but you normally do not open it.

We also added a `.gitignore` so secrets (`.env`) and local settings never reach GitHub.

## Virtual environment (`.venv`) and uv

A **virtual environment** is a project-local folder (`.venv/`) with its own Python interpreter
link and its own installed packages. Every project gets its own versions of libraries, so
projects never break each other, and `requirements.txt` describes exactly what is inside.

| Task | Plain pip | With uv |
|------|-----------|---------|
| Create `.venv` | `python -m venv .venv` | `uv venv` |
| Install packages | activate, then `pip install -r requirements.txt` | `uv pip install -r requirements.txt` (no activation) |
| Run a command inside it | activate, then `pytest` | `uv run pytest` (finds `.venv` automatically) |

uv does the same job as `venv` + `pip`, only much faster and without the "activate" step.

**In VS Code**: `Ctrl+Shift+P` → "Python: Select Interpreter" → choose `.venv`. Then Pylance
understands the imports and the Testing panel can run pytest.

**On this machine**: create `.venv` from the installed (signed) Python 3.15. Do not let uv
download its own Python build - Smart App Control may block it, like `specify.exe`.

The same applies to launchers inside `.venv\Scripts\` (`uvicorn.exe`, `pytest.exe`): run them
as `uv run python -m uvicorn ...` and `uv run python -m pytest`.

`.venv/` is gitignored: it is rebuilt from `requirements*.txt`, never committed.

### Is the virtual environment active?

- Terminal prompt starts with `(.venv)` → activated (VS Code does it automatically once
  `.venv` is the selected interpreter).
- VS Code status bar (bottom right) shows the interpreter, e.g. `3.15.0 ('.venv': venv)`.
- Check in the terminal: `(Get-Command python).Source` should point into `.venv\Scripts\`.
- With `uv run ...` activation does not matter: uv always uses the project's `.venv`.

## The run command explained

```powershell
uv run --env-file .env python -m uvicorn app.main:create_app --factory --app-dir backend --reload
```

| Part | Meaning |
|------|---------|
| `uv run` | run the following command inside the project's `.venv` |
| `--env-file .env` | load variables from `.env` (API key, passcode) as environment variables - read **once** at start |
| `python -m uvicorn` | start the uvicorn web server through the signed Python (not the blocked `uvicorn.exe`) |
| `app.main:create_app` | module `app/main.py`, object `create_app` |
| `--factory` | `create_app` is a function that **builds** the app - call it first |
| `--app-dir backend` | look for the `app` package inside the `backend/` folder |
| `--reload` | restart automatically when `.py` files change (development only; not `.env`) |

Defaults: host `127.0.0.1` (only this computer), port `8000`. On Render the start command adds
`--host 0.0.0.0 --port $PORT` (reachable from outside, port chosen by the host) and no `--reload`.

## Key takeaways

- A Spec Kit project = normal repo + `.specify/` (engine) + agent commands (`.claude/skills/`).
- Corporate-style security (certificate interception, app control) is common; work around it
  without disabling protections.

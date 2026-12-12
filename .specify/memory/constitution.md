# AI English Teacher Constitution

AI English Teacher is a personal, single-user, non-commercial web app opened via a link on a phone.
An AI conversation partner starts and leads a short (5-10 min) spoken English conversation at B1
level, then shows feedback on the user's mistakes and pronunciation.

## Core Principles

### I. Simplicity First (MVP)

- Build the smallest thing that works for one user.
- A new feature, framework, or dependency MUST NOT be added without a clear, stated need.
- Code MUST be plain and readable; clever abstractions are avoided.

Rationale: the owner is learning; a small project is easier to understand, test, and change.

### II. Free Tier First

- The app MUST run at zero cost (free API tiers, free hosting).
- Any paid service requires an explicit decision by the owner, recorded in the feature plan.

Rationale: this is a personal learning project; cost is only accepted when the free option is
proven insufficient.

### III. Mobile First (iPhone Safari)

- The primary target is Safari on iPhone.
- The app MUST also work in a desktop browser (Chrome/Edge on Windows) for development testing.
- Audio (microphone and playback) MUST start only after a user tap.
- Any deployed version MUST be served over HTTPS (required for microphone access).

Rationale: the app is used daily on a phone; desktop testing keeps the feedback loop fast.

### IV. Secrets Stay Secret

- API keys MUST NOT appear in frontend code or in the git repository.
- Secrets live in environment variables or a gitignored `.env` file.
- The browser talks to paid/keyed APIs only through a server-side component or short-lived tokens.

Rationale: anything in frontend code or a public repo can be read and abused by anyone.

### V. Testable by Design

- Every feature spec MUST have clear acceptance criteria that the owner can verify manually.
- Core backend logic MUST have simple automated tests (pytest).

Rationale: the owner is a test automation engineer; clear criteria make "done" unambiguous.

## Additional Constraints

- All code, documentation, comments, and commit messages are written in English.
- Technology stack choices are made in each feature plan, not in this constitution.

## Development Workflow

- Work follows the Spec Kit flow: constitution → specify → (clarify) → plan → tasks →
  (analyze) → implement.
- Each plan MUST include a short check against the five principles above.

## Governance

- This constitution takes precedence over other project practices.
- The owner can amend it at any time; each amendment updates the version and the
  Last Amended date.
- Versioning follows semantic versioning: MAJOR for removed or redefined principles, MINOR for
  new principles or sections, PATCH for wording fixes.

**Version**: 1.0.0 | **Ratified**: 2026-12-12 | **Last Amended**: 2026-12-12

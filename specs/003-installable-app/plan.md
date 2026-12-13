# Implementation Plan: Installable App

**Branch**: `feature/003-installable-app` | **Date**: 2026-12-12 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Make the existing web app installable on the iPhone home screen as a Progressive Web App (PWA).
A web app manifest and Apple-specific tags give the app its name ("Fidgy"), icon and colours and
make it open full screen. Icons are cut once from Fidgy's existing base picture. A small service
worker never caches the app itself (every load comes from the network, so updates arrive at once)
and only keeps a no-connection page with a "Try again" button. The manifest and the service worker
are plain static files in `frontend/`, served by the existing `FrontendFiles` with `no-cache`.
A short guide in `docs/` explains how to install the app. No new dependencies, no paid services.

## Technical Context

**Language/Version**: unchanged - Python 3.13 (Render) / 3.15 (local) backend; plain JavaScript,
HTML and CSS frontend; PNG icons

**Primary Dependencies**: unchanged - FastAPI, Uvicorn (server). The manifest and the service
worker are built into the browser. Icons are made once with PowerShell + System.Drawing (already
used in feature 002), not at run time.

**Storage**: the service worker's Cache Storage holds only the no-connection page and the files it
needs (research R3); nothing else is stored on the phone.

**Testing**: pytest for the new static files (served at the root, right content type, `no-cache`,
manifest fields); manual validation of the Gherkin scenarios on desktop and iPhone (quickstart.md)

**Target Platform**: iPhone Safari, added to the home screen (primary); desktop Chrome/Edge
(development)

**Project Type**: web application (existing `backend/` + `frontend/`)

**Performance Goals**: no slower than the browser version - network-first adds no waiting; the
no-connection page appears within 3 s offline (SC-005)

**Constraints**: zero cost; no stale copies of the app on the phone (FR-011); colours stay in
`theme.css` except the two values the manifest must repeat (research R4)

**Scale/Scope**: one user; 4 new static files + 4 icons; small changes to `index.html` and
`app.js`; no backend code change expected

## Central configuration (tunable values)

| Name | Where | Value | Source |
|------|-------|-------|--------|
| App name / short name | `frontend/manifest.json`, `apple-mobile-web-app-title` in `index.html` | "AI English Teacher" / "Fidgy" | FR-003 |
| Theme and background colour | `frontend/manifest.json`, `theme-color` meta | `#EEEDFE` (= `--color-bg`) | FR-005, FR-008, research R4 |
| Status bar style | `apple-mobile-web-app-status-bar-style` in `index.html` | `default` | FR-005, research R2 |
| Offline cache name | `frontend/sw.js` (`CACHE_NAME`) | `fidgy-offline-v1` - bump when the offline page changes | FR-009, research R3 |
| Icons | `frontend/img/icons/` | 180, 192, 512 px PNG + 512 px maskable | FR-002, research R1 |

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Status |
|-----------|-------|--------|
| I. Simplicity First | No framework, no PWA library, no build step; one manifest, one ~40-line service worker, one offline page | PASS |
| II. Free Tier First | PWA install is free; App Store (99 USD/year) rejected (research R5) | PASS |
| III. Mobile First (iPhone Safari) | Designed for Safari "Add to Home Screen"; safe areas kept; desktop keeps working | PASS |
| IV. Secrets Stay Secret | New files are public static files with no secrets; the service worker never caches API answers or tokens | PASS |
| V. Testable by Design | Gherkin scenarios for every story; pytest for the served files | PASS |

Re-check after Phase 1 design: PASS (no change - design added no dependency or service).

## Project Structure

### Documentation (this feature)

```text
specs/003-installable-app/
├── plan.md              # This file
├── research.md          # Phase 0 decisions R1-R5
├── data-model.md        # App identity, offline cache
├── quickstart.md        # How to validate the feature
├── contracts/
│   └── pwa.md           # Files, URLs, headers and manifest fields the code relies on
├── checklists/
│   └── requirements.md  # Spec quality checklist
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
frontend/
├── manifest.json        # NEW: name, short_name, icons, display standalone, colours
├── sw.js                # NEW: service worker - network-first, offline page only
├── offline.html         # NEW: "No connection" page with a Try again button
├── img/icons/           # NEW: icon-180.png, icon-192.png, icon-512.png, icon-maskable-512.png
├── index.html           # + manifest link, apple-touch-icon, apple title/status bar, theme-color
└── app.js               # + register the service worker on load

backend/tests/
└── test_pwa.py          # NEW: manifest, service worker and icons are served correctly

docs/
└── install-on-iphone.md # NEW: the install guide (FR-012)
```

**Structure Decision**: keep the existing layout. All PWA files are static files in `frontend/`,
so the existing static file server serves them at the site root with `no-cache`, and the backend
needs no new routes. The service worker must sit at the root (`/sw.js`) so it may control the
whole app.

## Phase 0 and Phase 1 outputs

- [research.md](./research.md): R1 icons, R2 full screen and status bar on iOS, R3 service worker
  and updates, R4 colours outside `theme.css`, R5 alternatives (native app, no service worker)
- [data-model.md](./data-model.md): AppIdentity, OfflineCache
- [contracts/pwa.md](./contracts/pwa.md): URLs, content types, headers, manifest fields
- [quickstart.md](./quickstart.md): validation steps

## Risks

| Risk | Mitigation |
|------|------------|
| Microphone does not work in the installed app on the owner's iOS | checked first in US2 validation; if it fails, the guide tells the owner to use Safari until it is fixed |
| The status bar looks wrong (white text on light violet) | style `default` chosen (R2); checked on the iPhone after merge, one meta value to change |
| A broken service worker keeps showing the offline page | it caches nothing but the offline page and never answers online requests from the cache; `CACHE_NAME` bump replaces it; the guide explains removing and re-adding the icon as a last resort |
| Render cold start looks like a frozen app | background colour shown while loading (FR-008); guide mentions the first launch after a break can take up to a minute |

## Validation and delivery

- Desktop: the owner checks the manifest and the offline page locally (`http://localhost:8000`).
- iPhone validation happens **after merge** on Render (HTTPS is needed for the service worker,
  and Render deploys only `main`). Problems are fixed in a follow-up pull request.

## Complexity Tracking

No constitution violations - nothing to justify.

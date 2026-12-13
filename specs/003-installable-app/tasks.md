---

description: "Task list for feature 003 - Installable App"
---

# Tasks: Installable App

**Input**: Design documents from `/specs/003-installable-app/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/pwa.md, quickstart.md

**Tests**: standard mode (not test-first). The pytest task follows the files it covers
(constitution principle V). Phone behaviour is validated manually with the Gherkin scenarios.

**Organization**: tasks are grouped by user story so each story can be built and checked on its own.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependency on unfinished tasks)
- **[Story]**: the user story the task belongs to (US1-US4)

---

## Phase 1: Setup

**Purpose**: the icons first, so the owner can see them early

- [X] T001 Create the icons from `frontend/img/fidgy/base.jpg` with a one-off PowerShell + System.Drawing script (research R1): `frontend/img/icons/icon-180.png`, `icon-192.png`, `icon-512.png` and `icon-maskable-512.png` (face at 80 % on `#EEEDFE`), all opaque

---

## Phase 2: Foundational (blocking prerequisites)

**Purpose**: the app identity every story builds on

- [X] T002 Create `frontend/manifest.json` with the fields of data-model.md `AppIdentity` (`name`, `short_name`, `start_url`, `scope`, `display`, `theme_color`, `background_color`, `icons`)
- [X] T003 Add a comment in `frontend/theme.css` listing the places that repeat `--color-bg` (manifest, `theme-color` meta, maskable icon background) per research R4

**Checkpoint**: manifest and icons exist and are served by the static file server.

---

## Phase 3: User Story 1 - Open the app from the home screen like a normal app (Priority: P1) 🎯 MVP

**Goal**: the app has Fidgy's icon and name and opens full screen from the home screen.

**Independent Test**: add the app to the home screen and open it from the icon (spec US1).

- [X] T004 [US1] Add the head tags from contracts/pwa.md to `frontend/index.html` (manifest link, apple-touch-icon, `mobile-web-app-capable`, `apple-mobile-web-app-title`, status bar style `default`, `theme-color`); keep `viewport-fit=cover`
- [X] T005 [US1] Check `frontend/styles.css` safe-area paddings cover all four screens in standalone mode (FR-005); add `env(safe-area-inset-*)` where content can reach the screen edges
- [X] T006 [US1] Owner validation: desktop (DevTools Application > Manifest, quickstart.md); iPhone after merge (spec US1 scenarios) - confirmed by the owner on the iPhone 2026-12-13

---

## Phase 4: User Story 2 - Practise from the installed app exactly as in the browser (Priority: P2)

**Goal**: the full session works from the icon, and a launch without internet shows a friendly page.

**Independent Test**: one full session from the icon; then open the app in flight mode (spec US2).

- [X] T007 [P] [US2] Create `frontend/offline.html` per contracts/pwa.md (links `theme.css`, icon, "No internet connection", `button#retry` loading `/`), colours only via `--color-*` variables
- [X] T008 [P] [US2] Create `frontend/sw.js` per research R3 and contracts/pwa.md (`CACHE_NAME` from data-model.md `OfflineCache`; install caches the three offline files, activate deletes other caches, fetch handles navigations network-first with the offline page as fallback)
- [X] T009 [US2] Register the service worker in `frontend/app.js` `init()` after load, only if supported; log a failure, never block the app
- [X] T010 [US2] Add `backend/tests/test_pwa.py`: `/manifest.json` fields (data-model.md `AppIdentity`), `/sw.js` JavaScript content type, `/offline.html`, the four icons as PNG, all with `Cache-Control: no-cache`; run the whole pytest suite (55 passed)
- [ ] T011 [US2] Owner validation: desktop offline check (quickstart.md); iPhone full session and flight-mode launch after merge

---

## Phase 5: User Story 3 - Get updates without reinstalling (Priority: P3)

**Goal**: a fresh start of the installed app shows the newest version.

**Independent Test**: deploy a visible change, reopen the app from the icon (spec US3).

- [X] T012 [US3] Verify locally that with the service worker active a changed frontend file is visible after a reload and that Cache Storage holds only `fidgy-offline-v1` (FR-010, FR-011) - checked in headless Edge: worker active, 3 cached files, offline page after stopping the server, Try again brings the app back
- [ ] T013 [US3] Owner validation on the iPhone with the first deploy after merge

---

## Phase 6: User Story 4 - Follow a short install guide (Priority: P4)

**Goal**: a guide in the repository explains install, microphone, updates and removal.

**Independent Test**: install the app using only the guide (spec US4).

- [X] T014 [P] [US4] Write `docs/install-on-iphone.md` (FR-012): add to home screen, first launch and the passcode, microphone permission, first launch after a break can take up to a minute, how updates arrive, removing the app, troubleshooting (offline page, re-adding the icon)
- [X] T015 [US4] Link the guide from `README.md`
- [X] T016 [US4] Owner validation: install on the iPhone using only the guide (SC-001) - confirmed by the owner 2026-12-13

---

## Phase 7: Polish & Cross-Cutting Concerns

- [X] T017 Secret check of all new files (FR-014) and a desktop smoke test of a short session (FR-013)
- [X] T018 Write the learning note `docs/learning/11-feature-003.md` and add it to `docs/learning/README.md`

---

## Dependencies & Execution Order

- Setup (T001) → Foundational (T002, T003) → US1 (T004-T006) → US2 (T007-T011) → US3 (T012-T013);
  US4 (T014-T016) can start after Foundational.
- US3 needs the service worker from US2.
- Owner validations on the iPhone (T006, T011, T013, T016) happen after merge, on Render.

## Parallel Opportunities

- T007 and T008 (different new files).
- T014 in parallel with US2 and US3.

## Implementation Strategy

MVP = US1 (icon, name, full screen). US2 makes it safe to use offline, US3 confirms updates,
US4 documents the install. All stories are small; they ship together in one pull request.

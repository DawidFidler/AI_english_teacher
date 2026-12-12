# 10 - Feature 002: the second feature, on its own branch

Feature 002 ("Partner look and feel") gave the partner a face (Fidgy), a name, a male voice, a
time bar instead of the countdown and a colourful style. It was the first feature built on a
**feature branch** (`feature/002-partner-look-and-feel`, see note 09) and merged by pull request.

## The full flow, in order

| Step | Command | What came out |
|------|---------|---------------|
| Branch | `/speckit-specify` → git hook `speckit.git.feature` | branch created before the spec |
| Spec | `/speckit-specify` | 3 user stories, FR-001..FR-016, Gherkin scenarios |
| Clarify | `/speckit-clarify` | 6 answers; one of them added a whole new user story (US4, colours) |
| Plan | `/speckit-plan` | research R1-R6, data model with a **state machine**, UI contract, quickstart |
| Tasks | `/speckit-tasks` | 26 tasks, one validation task per story |
| Analyze | `/speckit-analyze` | 8 findings; 7 fixed, 1 (G1) **accepted as a risk** and written into the plan |
| Implement | `/speckit-implement` | run in slices, with a stop for the owner's review |

## Lessons

- **Not every plan artifact is mandatory.** Only `plan.md` is. `research.md`, `data-model.md`,
  `contracts/` and `quickstart.md` exist when someone will use them.
- **Stop for a review early.** The first task slice ended with "show Fidgy on the start screen".
  The owner rejected the hand-drawn SVG - after 5 tasks, not after 26.
- **A rejected design changes the plan, not the spec.** SVG → generated image frames changed
  research R5, the contract and five task descriptions. The requirements (FR) stayed the same;
  the new look went into *Assumptions* and a *Clarifications* entry, so the "why" is recorded.
- **Task IDs stay stable.** Moved or reworded tasks keep their ID, new ones get the next free
  number (T027), and a note in `tasks.md` says what changed.
- **New idea during testing = spec change first.** "Put Fidgy on the passcode screen too" became
  FR-020 + a Gherkin scenario + T027 before any code was written.
- **Record decisions that were *not* taken.** G1 (no preview server for branches) and the voice
  change (Puck → Orus, chosen by ear) are written down, so nobody "fixes" them later by accident.
- **Test what the user really runs.** The mouth did not move because the browser used an old
  cached `audio.js`. The simulated test passed; the real path did not. Fix: the server sends
  `Cache-Control: no-cache`, and a pytest test guards it.
- **Measure, don't guess.** Image consistency was checked pixel by pixel, text contrast was
  computed for every colour pair actually used (WCAG AA 4.5:1).

## Working with generated images

1. One base image, then "keep everything identical, change ONLY X" edits in the same chat.
2. Check that variants differ only where intended (here: < 1.2 % of pixels, only in the face).
3. Use only the changed part (eyes, mouth) as small overlays on the base - no flicker, 156 KB total.
4. Keep the large originals out of git (`fidgy-originals/` is in `.gitignore`).

## A change after "done", before the merge

After all tasks were ticked and pushed, the owner found Fidgy too small. Because the pull request
was **not merged yet**, the change went into feature 002 instead of a new feature 003:

1. **Proof of concept first** - a throw-away page with two layouts (`poc-big-fidgy.html`) let the
   owner choose by looking, not by reading. It was deleted after the decision.
2. **Spec** - FR-021 to FR-024, SC-007, three Gherkin scenarios, a Clarifications entry.
3. **Plan** - research R7 records the decision and the rejected alternatives.
4. **Tasks** - T028-T033 appended; existing IDs unchanged.
5. **Code**, then a second commit on the same branch - the open pull request updates by itself.

Rule of thumb: open pull request + same topic → extend the feature; merged or a new topic → new feature.

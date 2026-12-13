# 12 - Feature 004: topics and scenes

Feature 004 ("Topics and scenes") lets the user choose what to talk about before a session:
free chat, "Surprise me", one of 8 topics or one of 8 role-play scenes. It came from real use:
every conversation started with "What did you do today?".

## The flow, in order

| Step | Command | What came out |
|------|---------|---------------|
| Branch | `/speckit-specify` → git hook | `feature/004-topics-and-scenes`, made from `main` after 003 was merged |
| Spec | `/speckit-specify` | 4 user stories, FR-001..FR-012; the topic lists are written into the FRs |
| Clarify | skipped | no open questions |
| Plan | `/speckit-plan` | research R1-R5, contract **changes** to the existing API, quickstart |
| Tasks | `/speckit-tasks` | 19 tasks; it also ticks the feature 003 checks the owner confirmed |
| Implement | `/speckit-implement` | everything except talking with Fidgy (needs the real key) |

## Lessons

- **Two ideas, two features.** Topics (004) and Fidgy's memory (005) both change the prompt and
  the start screen. Built in parallel they would collide; built one after another, 005 starts
  from the merged 004.
- **A prompt can be data.** Topics are not 18 copies of Fidgy's rules. The rules stay in one
  text (`prompts.py`); each topic is a small record (name, roles, guidance) in `topics.py`, and a
  function joins "rules + today's section". Adding a topic is one new line of data.
- **Don't ask a language model to be random.** "Start in a varied way" still gives the most
  likely opening. The server picks a random opening angle in code (`random.choice`), and the
  prompt only says which one to use. In tests the random generator is fixed, so results repeat.
- **Changing an existing API: write only the difference.** `contracts/api-changes.md` lists the new
  fields and points to the original contract of feature 001; the old contract got a pointer back.
- **Validate input before spending money.** An unknown `topic_id` is rejected with 422 *before*
  any Gemini token is created - a test checks that the token counter stays at zero.
- **A new control can break an old requirement.** The picker made the start screen too tall: it
  scrolled at 375 x 812 and the Start button was off screen in landscape (feature 002 says the
  screens fit without scrolling). Measuring `scrollHeight` found it; a smaller ring fixed it.

## A change after review, before the merge

The owner tried the first version and found two things: the plain drop-down list looked raw and
the screen did not fit in Chrome's device emulator, and 5 minutes is too long for testing. The
feature was not merged yet, so the same feature was changed (the way of note 08):

1. **Spec first**: a new user story US5 (session length), new requirements FR-013..FR-017 and two
   entries under *Clarifications* - the "why" of the change stays in the spec.
2. **Plan and research**: research R5 got a "Revised" block that keeps the original decision
   below it; R6 explains the session length. The contract and the data model got the new fields.
3. **Tasks**: new IDs T020-T027 were appended; T007/T008 keep their IDs with a note that their
   result was replaced. Nothing was renumbered.
4. **Then code** - and the requirement "fits without scrolling" became measurable: five screen
   sizes (360 x 640 to 412 x 915, plus landscape) checked with `scrollHeight`.

Small lessons on the way:

- **A tall control is often the real problem.** The drop-down was only part of it; the two radio
  buttons with long labels took the most room. As one-line "pills" they made the screen fit.
- **Class names can collide.** The new pills were first called `.bubble`, which already meant the
  floating bubbles in the background - renamed to `.pill` before anything broke.
- **Validate every new value on the server.** The session length comes from the browser, so the
  server accepts only 180, 300 or 600 seconds and refuses anything else before using any AI.

## The teacher went quiet

In a 3-minute hotel scene Fidgy checked the owner in, wished a nice day and said nothing more.
Two causes, two fixes (research R7):

- **The model thought the task was done.** "Check the guest in" is finished in a minute. Now each
  scene is a list of 5-6 steps (check-in, room wishes, breakfast, places nearby, a problem with
  the room, a taxi), and the base rules say: every turn ends with a question, never say goodbye
  before the wrap-up message, after the last step invent a new situation.
- **A voice model never starts talking on its own.** It only answers what it hears. If both sides
  are quiet, the silence lasts until the end. The app now counts quiet seconds (no voice from
  Fidgy, microphone below a small level, Button not held) and after 10 seconds sends a short text
  from the server: "continue with a new, simple question".

Lesson: **test the real experience, not only the requirements.** Every acceptance scenario of US2
passed - Fidgy did introduce the roles and stayed in role. Nobody had written "the scene lasts the
whole session", so it took a real 3-minute conversation to find out. The new scenario is now in
the spec (FR-018 to FR-020, SC-009).

## Files

- Spec and design: `specs/004-topics-and-scenes/`
- Topics and scenes: `backend/app/topics.py`

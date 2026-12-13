# Research: Topics and Scenes

Decisions for [plan.md](./plan.md). Format: Decision / Rationale / Alternatives considered.

## R1 - Where the catalogue lives

**Decision**: one Python module `backend/app/topics.py` with plain data (tuples of small frozen
dataclasses). The server sends the public part (id, name, group) to the browser in the
`/api/unlock` response; the guidance text never leaves the server.

**Rationale**: FR-010 and feature 001 research R2: Fidgy's rules are locked into the Live token on
the server. One module = one place to edit topics. Sending the list with unlock avoids a second
request and a second endpoint; the start screen is only reachable after unlock anyway.

**Alternatives considered**: list duplicated in `index.html` (two places to keep in sync); a
separate `GET /api/topics` (one more endpoint and request for the same result); a JSON/YAML file
(no benefit over Python data, needs parsing and validation).

## R2 - Building the instruction

**Decision**: `build_partner_instruction(choice)` returns `PARTNER_SYSTEM_INSTRUCTION` (base rules,
unchanged except the opening line) followed by a section "Today's conversation:" written for the
chosen topic, scene or free-chat angle. `create_live_token` gets the finished instruction as a
parameter instead of reading the constant. The kickoff message stays the same.

**Rationale**: the base rules (B1, no corrections, no Polish, wrap-up) stay in one place and apply
to every choice (FR-011). Putting the topic section last gives it weight in the model's attention.

**Alternatives considered**: a separate prompt per topic (rules copied 18 times); sending the topic
in the kickoff message from the browser (the browser could change Fidgy's behaviour - against
FR-010).

## R3 - Variety in free chat and "Surprise me"

**Decision**: the server picks the free-chat angle and the "Surprise me" entry with
`random.choice` (the random generator is a parameter, so tests can fix it). Angles are short
everyday starting points, e.g. "something that made the learner smile this week", "a small
everyday object they could not live without", "the weather and how it changes their plans",
"a place in their town they like". The instruction says: start from this angle, do not open
with "How was your day?" unless that is the angle.

**Rationale**: a language model asked to "be varied" still tends to repeat its most likely
opening; a random choice made in code guarantees different starts (SC-004). Random choice by the
server also keeps "Surprise me" inside the list (spec edge case).

**Alternatives considered**: asking the model to pick a random topic (not really random, tends
to repeat); a rotating counter (needs stored state on the server, which restarts on Render).

## R4 - Role-play prompting

**Decision**: each scene has `fidgy_role`, `learner_role` and `setting`. The scene section tells
Fidgy: greet as Fidgy, explain both roles in one or two simple sentences ("Let's play a scene:
I'm the waiter and you are a guest in a restaurant."), then speak only as his character; if the
learner is lost or steps out of the scene, help in simple English and return to the scene;
at the wrap-up message, end the scene with a friendly goodbye. The "never correct" rule stays.

**Rationale**: covers FR-005 and the spec edge cases with a short, testable text.

**Alternatives considered**: Fidgy plays the role without introducing it (confusing for a B1
learner); a separate "teacher voice" between scene turns (more model turns, less practice).

## R5 - Picker on the start screen

**Revised 2026-12-13** after the owner's review (the plain list looked raw and the screen did not
fit in Chrome's device emulator):

**Decision (revised)**: the start panel shows the current choice as a card (`button#topic-card`:
icon, name, roles for scenes, "Change"). Tapping it opens `dialog#topic-sheet`, a panel that
slides up from the bottom with all choices as bubbles (icon + name) in three groups; tapping a
bubble selects it and closes the panel. The talk mode and the session length use the same
bubble style: real radio inputs, visually styled as pills, so keyboard and screen readers keep
working. Icons are emoji sent with the catalogue (no image files). On screens lower than 700 px
the greeting bubble above the panel is hidden. The remembered choice and the topic chip on the
session screen stay as decided below.

**Rationale (revised)**: the card is one line tall and reads like part of the app; the panel has
room for 18 choices with icons; `<dialog>` gives the modal behaviour (focus, Escape, backdrop)
without custom code. Bubbles for talk mode and length replace two tall radio lists and make the
screen fit (FR-017).

**Original decision** (replaced): a native `<select id="topic-select">` with `<optgroup>`s "Talk", "Topics" and
"Role-plays" ("Talk" holds Free chat and Surprise me), styled as a pill inside the existing start
panel, with a short hint line under it showing the scene's roles. The options are created from
the unlock response. The chosen id is saved to `localStorage` on Start; on the start screen the
saved id is selected if it exists in the list, otherwise `free_chat` (FR-009). The session screen
shows the topic name returned by `/api/live-token` in a chip (`#session-topic`) - for "Surprise me"
this is the entry the server picked.

**Rationale**: iOS shows a native wheel picker - familiar, accessible, and only one line tall, so
the start screen still fits without scrolling. No custom dropdown code.

**Alternatives considered**: a grid of chips (18 chips do not fit next to the large Fidgy at
375 px); a separate topic screen (one more step before every session - against SC-001); later
also: keeping the native select (rejected by the owner as too plain).

## R7 - Keeping the conversation going (added 2026-12-13)

**Problem seen by the owner**: in a 3-minute hotel scene Fidgy checked the guest in within a
minute, wished a nice day and went silent for the rest of the session.

**Decision**: two layers.

1. **Prompt**: the base rules say that Fidgy leads for the whole session, ends every turn with a
   question or prompt, never says goodbye before the wrap-up message, and continues with a next
   part, a small complication or a related question when a subject runs out. Each scene gets
   `steps` - 5 or 6 ordered parts worked through one by one; after the last step Fidgy invents a
   new related situation.
2. **Silence nudge in the app**: a voice model only answers what it hears; if both sides are
   quiet, nothing ever happens. The app tracks the last activity (Fidgy's audio playing or
   arriving, transcripts, the user's microphone above a small level, the user holding the turn in
   Button mode). After `NUDGE_AFTER_SECONDS = 10` without activity during an active session (not
   while wrapping up), it sends the server's `nudge_message` as text, like the wrap-up message, and
   starts counting again.

**Rationale**: the prompt fixes the cause (the model thinks the task is done); the nudge is a
safety net for silence from any cause (the user thinking, the model waiting). The nudge text
comes from the server, so all prompts stay in one place (feature 001 research R2). No extra AI
call: the text goes into the open Live session.

**Alternatives considered**: only a stronger prompt (does not help when both are silent); a
shorter nudge time such as 5 s (interrupts a learner who is still building a sentence); letting
the model detect silence itself (the Live API does not send turns on silence).

## R6 - Session length

**Decision**: `config.SESSION_LENGTHS_SECONDS = (180, 300, 600)`, default `SESSION_SECONDS = 300`.
Each length gets its timing from two constants: wrap-up 20 s before the end, hard stop 30 s after
it (the same as the current 280 / 330 for 5 minutes). `/api/unlock` sends the three timings; the
browser sends `session_seconds` with the live-token request; the server rejects other values with
422 before creating a token and adds "This session lasts about N minutes." to Fidgy's
instruction. The browser runs the time bar, wrap-up and hard stop from the chosen timing. The
length is not remembered: 5 minutes is selected every time (owner's choice).

**Rationale**: timing values stay in one place on the server, as before; validating on the server
keeps the browser from asking for e.g. a 2-hour session (FR-015). The Live token already allows
30 minutes (`LIVE_TOKEN_EXPIRE_SECONDS = 1800`), enough for 10 minutes plus the grace period.

**Alternatives considered**: a free slider (more choice than needed, harder to test); computing
the timing in the browser (two places for the same rule); remembering the length (the owner wants
5 minutes as the normal start).

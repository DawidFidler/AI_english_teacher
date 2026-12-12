# Backlog - ideas and next steps

Ideas waiting for a decision. When an idea is taken into work, note where it went
(a spec change in an existing feature, or a new feature `specs/NNN-...`), then cross it out.

Legend: **[001]** = change inside feature 001 (still open) · **[new]** = future feature ·
**[ops]** = operations/setup, no spec needed

## Feature 001 - still open (from tasks.md)

- [x] T024 Validate all User Story 1 scenarios on desktop (2026-12-12)
- [x] T025 Deploy to Render + first iPhone test - works (2026-12-12)
- [ ] User Story 2 - feedback after the conversation (T026-T032)
- [ ] User Story 3 - passcode lock-out (T033-T037)
- [ ] Polish (T038-T040)

## Ideas

- [x] ~~**[001] Partner interrupts too fast.**~~ → spec FR-018 to FR-020, tasks T041-T047 (manual check T047 pending). A short pause to think makes the partner start
  talking. Options: (a) the partner waits longer in silence (tune voice activity detection),
  (b) push-to-talk / "I'm done" button, (c) both, with a setting. Important for weaker
  speakers. *(2026-12-12)*
- [x] ~~**[001 / US2] Transcript punctuation is guessed.**~~ → spec FR-021. Speech has no punctuation; Gemini's
  transcription adds full stops at thinking pauses ("I needed to commute to my office. By train,
  so..."). Feedback must not report these as the user's mistakes (no punctuation/capitalisation
  or sentence-fragment errors); judge words and grammar only. Add to the spec before US2.
  *(2026-12-12)*
- [x] **[ops] Hosting.** Deployed to Render (2026-12-12). Plan says Render (free, HTTPS). Vercel was suggested - compare before
  deploying (Vercel is serverless: in-memory lock-out would not be reliable). *(2026-12-12)*
- [ ] **[ops] See free-tier usage.** Where to check Gemini API usage and limits (AI Studio
  usage / rate-limit pages). Maybe show "limit reached" clearly in the app (already FR-013).
  *(2026-12-12)*
- [ ] **[new] Second user (girlfriend).** Spec assumes a single user. Sharing the passcode works
  today; separate levels or history would need a new feature. *(2026-12-12)*

## Out of scope in feature 001 (from the spec) - candidates for later features

- [x] [new] Animated avatar named Fidgy - done in feature 002 (generated 3D-film frames, male
  voice, time bar, violet theme). *(2026-12-12)*
- [ ] [new] Fidgy's look based on the owner's photo - regenerate the frame set from a photo with
  the same prompts (research R5 of feature 002); no code change needed. *(2026-12-12)*
- [ ] [new] Session history between days
- [ ] [new] Choosing topics or English level

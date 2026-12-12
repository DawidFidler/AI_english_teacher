# Research: Partner Look and Feel

Decisions for feature 002. Format: Decision / Rationale / Alternatives considered.

## R1. Male voice (FR-008)

- **Update 2026-12-12**: after listening tests the owner chose `Orus` (Puck and Fenrir did not sound
  right in the live conversation). The decision below is the original plan.
- **Decision**: lock the prebuilt voice `Puck` into the Live token through the existing
  `LIVE_VOICE` config (`speech_config.voice_config.prebuilt_voice_config.voice_name`, already
  supported by `_live_connect_config()` in feature 001). Fallback order if it sounds wrong or is
  refused: `Fenrir`, then `Orus`.
- **Rationale**: Gemini's prebuilt voices include several male ones; Google describes `Puck` as
  "upbeat", which fits a young, playful character. One config value, no cost. The voice is part of
  the token constraints, so the browser cannot change it.
- **Alternatives considered**: `Charon` (male, "informative" - calmer, more like a lecturer);
  a separate text-to-speech service (extra cost and latency, breaks speech-to-speech).
- **Check**: the voice name list is not in the SDK; it is validated only when the Live session
  starts. The first manual test confirms it (quickstart step 3).

## R2. Mouth moves with the voice (FR-003)

- **Decision**: add one `AnalyserNode` to the existing playback path in `audio.js`
  (each 24 kHz buffer source → analyser → destination). `avatar.js` reads the time-domain data
  once per `requestAnimationFrame`, computes the RMS loudness, smooths it (fast attack, slower
  release) and maps the mouth opening (0-1) to one of three mouth frames: closed, half open,
  open (research R5). Below `MOUTH_OPEN_THRESHOLD` the mouth is closed.
- **Rationale**: the voice that the user hears is exactly the audio that drives the mouth, so they
  can never drift apart; the analyser is built into Web Audio (free, no dependency) and reading it
  costs microseconds. Loudness-based movement is what the spec assumes (no phoneme lip-sync).
- **Alternatives considered**: animate the mouth on a fixed loop while audio is queued (looks
  fake, keeps moving in pauses); use the transcript text timing (arrives late and in chunks);
  phoneme lip-sync libraries (out of scope, heavy).

## R3. Partner state from existing signals (FR-004, FR-014, data-model PartnerState)

- **Decision**: a small state machine in `avatar.js`, fed by `app.js`:
  - `waiting` - while connecting;
  - `speaking` - while partner audio is playing (`audio.isPlaying()`); wins over everything;
  - `listening` - automatic mode: microphone RMS above `LISTEN_LEVEL` within the last ~700 ms;
    button mode: between "Speak" and "Done";
  - `thinking` - after the user's turn ended (automatic mode: listening stopped and an input
    transcription arrived; button mode: "Done" tapped) until partner audio starts, at most
    `THINKING_TIMEOUT_MS` (4 s), then `idle`;
  - `idle` - otherwise.
- **Rationale**: all inputs already exist in feature 001 (`isPlaying`, transcription callbacks,
  `userSpeaking`, the microphone frames), so no new connection or service is needed. The mic
  level is computed from the 16 kHz frames the app already processes. Echo cancellation keeps the
  partner's voice out of the mic level.
- **Alternatives considered**: use Gemini's server-side voice-activity events (not sent to the
  client in the current SDK messages); a separate voice-activity library (new dependency).

## R4. "Playful violet" colours and contrast (FR-017 to FR-019)

- **Decision**: one file `frontend/theme.css` with CSS custom properties. Palette (from a
  tested ramp):

  | Variable | Value | Use |
  |----------|-------|-----|
  | `--color-bg` | `#EEEDFE` | page background (gradient start) |
  | `--color-bg-end` | `#CECBF6` | page background (gradient end, soft vertical gradient) |
  | `--color-surface` | `#FFFFFF` | cards |
  | `--color-text` | `#26215C` | body text |
  | `--color-text-muted` | `#534AB7` | hints, labels |
  | `--color-primary` | `#534AB7` | main buttons (white text) |
  | `--color-accent` | `#D4537E` | decorations, time bar fill (no text on it) |
  | `--color-accent-strong` | `#993556` | pink buttons/labels with white text |
  | `--color-danger` | `#A32D2D` | End button, "You said" |
  | `--color-success` | `#27500A` | "Better" |

  Measured WCAG contrast: text on background 12.5:1, text on card 14.4:1, muted on background
  6.0:1, white on primary 6.9:1, white on accent-strong 7.0:1, "You said" red on white 7.1:1,
  "Better" green on white 9.4:1 - all above 4.5:1 (FR-018). White on `#D4537E` is only 3.9:1,
  so that pink is never used behind text.
  Check of the pairs actually used in `styles.css` (task T022, 2026-12-12): all at least 6.0:1
  except two at 4.45:1 - the page title (large bold text, needs only 3:1) and the small "You"
  label on the user's transcript bubble, which was changed to `--color-text` (9.3:1).
  Added `--color-danger-soft` `#FCEBEB` for error messages (danger text on it 6.1:1).
- **Rationale**: custom properties are plain CSS (no build step) and give the "one place" the spec
  asks for. Red/green for mistakes keep their meaning (US4 scenario 3).
- **Alternatives considered**: a CSS framework or theme library (dependency, against principle I);
  colours spread through `styles.css` (breaks FR-019).

## R5. Avatar technique (FR-001, FR-002, FR-005, FR-016)

- **Decision** (revised 2026-12-12 after the owner's review of the first drawing): **pre-rendered
  frames** of Fidgy in a stylised 3D animated-film look, generated by the owner with a free image
  generator (Gemini app) from one base image plus "change only X" edits, so every frame is
  pixel-aligned with the base.
  - Frames (`frontend/img/fidgy/`, 640×640 JPEG, 156 KB in total): full frames `base`, `wave-1`,
    `wave-2`; small overlay crops `blink`, `thinking`, `listening` (eyes area) and `mouth-half`,
    `mouth-open` (mouth area), placed exactly over the base.
  - Layers: base image → eyes layer → mouth layer. `data-state` picks the eyes overlay
    (thinking, listening), the blink timer shows `blink` for about 150 ms, the mouth level picks the
    mouth overlay. The start-screen wave swaps the full frames `wave-1` / `wave-2`.
  - Whole-avatar motion (sway, breathe, lean, tilt) uses CSS `transform` on the image stack.
  - Originals stay out of git (`fidgy-originals/`, gitignored); prompts and the build step that
    makes the crops are described in `quickstart.md`.
- **Rationale**: the owner wants the quality of an animated film, which a hand-made SVG cannot
  reach. Generated frames cost nothing, need no library and stay small. Overlay crops (instead of
  swapping whole images) avoid flicker if two frames differ slightly. Changing the look later
  (to resemble the owner from a photo) means generating a new frame set with the same prompts -
  the code does not change.
- **Alternatives considered**: hand-made flat SVG (first implementation - rejected by the owner as
  too simple); photorealistic frames (spec asks for a cartoon look, and a realistic face with
  swapped mouths looks uncanny); paid talking-head services (HeyGen, D-ID, Simli - cost, against
  principle II); a real 3D model with three.js (heavy library, a 3D model to build, risk for iPhone
  smoothness); Lottie/Rive (extra library and an editor to learn).

## R6. Reduced motion and performance (FR-012, FR-013, SC-002)

- **Decision**: animate only `transform` and `opacity` (compositor-friendly); one
  `requestAnimationFrame` loop that runs only while a session or the start screen is visible;
  `@media (prefers-reduced-motion: reduce)` turns off sway, breathe and wave, keeping blink and
  the mouth. Audio playback is scheduled by Web Audio on its own thread, so the animation loop
  cannot delay it.
- **Rationale**: keeps the voice smooth on older iPhones and respects the accessibility setting.
- **Alternatives considered**: JavaScript-driven animation for everything (more main-thread
  work); no reduced-motion support (fails FR-013).

## R7. Large Fidgy layouts and lively background (FR-021 to FR-024)

- **Context**: after US1-US4 the owner found Fidgy too small inside a white card. A proof of concept
  (`poc-big-fidgy.html`, removed after the decision) showed two layouts on a 375 px phone; the owner
  chose "stage" for the greeting screens and "hero" for the session screen.
- **Decision**:
  - **Stage** (passcode, start): the white card is removed; Fidgy sits in a circle about 80 % of the
    screen width with a conic-gradient ring in primary, accent and accent-strong colours that turns
    slowly (the portrait itself counter-rotates, so it stays upright). Bubble and controls below.
  - **Hero** (session): Fidgy about 125 % of the width (sides cropped, centred), limited by the
    screen height; a CSS `mask-image` fades the picture's edges into the background. Status, time
    bar, hint and buttons sit on a frosted panel (`backdrop-filter: blur`) at the bottom.
  - **Background**: a fixed layer behind all screens with three large blurred colour blobs
    (`theme.css` colours) that drift slowly and 9 small bubbles that rise; only `transform` is
    animated. `prefers-reduced-motion` stops the ring, blobs and bubbles.
  - **Sharpness**: frames are rebuilt at 1024 px (the size of the generated originals) instead of
    640 px; the overlay positions are recomputed from the new crops. The feedback screen keeps its
    white card for readability of the long text.
- **Rationale**: the owner's review of the proof of concept; everything stays CSS + existing frames,
  no new dependency, no cost (constitution I, II).
- **Alternatives considered**: hero on every screen (greeting screens then lack room for the
  bubble and the passcode field); a static photo-like background picture (more bytes, would need a
  new generated image).

# Feature Specification: Partner Look and Feel

**Feature Branch**: `feature/002-partner-look-and-feel`

**Created**: 2026-12-12

**Status**: Draft

**Input**: User description: "Partner look and feel. Give the AI conversation partner a visible
character and make the session screen calmer.
1) Avatar: during the session the screen shows an illustrated (cartoon-style) young man with blond
hair as the conversation partner. He looks alive: blinks, moves slightly while idle, and his mouth
moves while he is speaking, in time with his voice. When the user is speaking he looks like he is
listening. Later his look will be adjusted to resemble the owner (based on a photo) - the design
must make changing the look easy.
2) Partner identity: the partner is called "Fidgy" (introduces himself by name) and speaks with a
male voice that matches the avatar.
3) Time indicator: replace the counting-down digital timer with a calm progress bar that shrinks as
the session goes on; no numbers by default. The user can still see roughly how much time is left.
Wrap-up and end behaviour stay unchanged.
Must stay free (no paid avatar or video service) and work smoothly on iPhone Safari.
Out of scope: realistic or photo-based video avatar, lip-sync to individual sounds, choosing between
several avatars, changes to feedback or passcode screens."

*Scope was later extended (transcript label, start-screen greeting, colourful style on all
screens) - see Clarifications.*

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See a living partner during the conversation (Priority: P1)

During a conversation the user sees their partner: an illustrated, cartoon-style young man with
blond hair. He looks alive - he blinks and moves a little even when nobody speaks. While he talks,
his mouth moves in time with his voice, so it is clear who is speaking. While the user talks, he
looks attentive, as if he is listening.

**Why this priority**: a face makes the practice feel like talking to a person instead of a
screen, which is the main goal of this feature.

**Independent Test**: start a session, watch the partner for the whole conversation and confirm
he is always visible, blinks and moves while idle, moves his mouth only while his voice is heard,
and looks like he is listening while the user speaks.

**Acceptance Scenarios**:

```gherkin
Scenario: Fidgy greets the user on the start screen
  Given the user has unlocked the app
  When the start screen is shown
  Then Fidgy is visible and animated
  And he waves in greeting

Scenario: Fidgy invites the user to enter the passcode
  Given the user opens the app
  When the passcode screen is shown
  Then Fidgy is visible, animated and waving
  And a speech bubble next to him asks the user to enter the passcode to talk with him

Scenario: Partner is shown during the session
  Given the user has started a session
  When the session screen is shown
  Then an illustrated young man with blond hair is visible as the partner

Scenario: Partner looks alive while nobody speaks
  Given a session is running
  And nobody is speaking
  When the user watches the partner for 10 seconds
  Then the partner blinks at least once
  And the partner moves slightly

Scenario: Mouth moves while the partner speaks
  Given a session is running
  When the partner's voice is heard
  Then the partner's mouth moves in time with the voice

Scenario: Mouth stops when the partner stops speaking
  Given the partner is speaking
  When the partner's voice stops
  Then the partner's mouth closes within half a second

Scenario: Partner listens while the user speaks
  Given a session is running
  When the user is speaking
  Then the partner looks like he is listening
  And his mouth does not move

Scenario: Partner looks thoughtful before he replies
  Given the user has just finished speaking
  When the partner has not started his reply yet
  Then the partner shows a short thinking look
  And the thinking look ends when he starts speaking
```

---

### User Story 2 - Talk with "Fidgy" in a male voice (Priority: P2)

The partner has a name, Fidgy, and a male voice that fits the avatar. He introduces himself by
name at the start of the conversation and answers with that name if the user asks.

**Why this priority**: a name and a matching voice complete the character, but the conversation
works without them.

**Independent Test**: start a session and confirm the partner introduces himself as Fidgy, speaks
with a male voice, and answers "Fidgy" when asked for his name.

**Acceptance Scenarios**:

```gherkin
Scenario: Partner introduces himself by name
  Given the user has started a session
  When the partner greets the user
  Then the partner says his name is Fidgy

Scenario: Partner speaks with a male voice
  Given a session is running
  When the partner speaks
  Then his voice is a male voice

Scenario: Partner tells his name when asked
  Given a session is running
  When the user asks the partner for his name
  Then the partner answers that his name is Fidgy

Scenario: Partner name is shown on the session screen
  Given the user has started a session
  When the session screen is shown
  Then the name "Fidgy" is visible near the partner

Scenario: Transcript labels the partner as Fidgy
  Given a session has ended
  When the feedback screen shows the transcript
  Then the partner's turns are labelled "Fidgy"
```

---

### User Story 3 - See time as a calm time bar (Priority: P3)

Instead of a clock counting down seconds, the session screen shows a bar that slowly shrinks as
the conversation goes on. The user can see at a glance roughly how much time is left without
being distracted by changing numbers. Wrap-up and end of the session work as before.

**Why this priority**: it makes the screen calmer, but it is a small change compared to the
avatar.

**Independent Test**: start a session, confirm no changing numbers are shown, the bar is full at
the start, about half at the middle and empty at the end, and the session still wraps up and ends
as before.

**Acceptance Scenarios**:

```gherkin
Scenario: Full bar at the start
  Given the user has started a session
  When the session screen is shown
  Then a full time bar is visible
  And no countdown numbers are shown

Scenario: Bar shrinks as time passes
  Given a session has been running for half of its length
  When the user looks at the time bar
  Then the bar is about half full

Scenario: Bar shows the session is ending
  Given the session has reached the wrap-up time
  When the user looks at the time bar
  Then the bar is almost empty
  And it looks different, showing that the session is ending

Scenario: End behaviour is unchanged
  Given a session is running
  When the session time is over
  Then the partner says goodbye
  And the session ends as before
```

---

### User Story 4 - Enjoy a colourful, friendly app (Priority: P4)

The whole app - passcode, start, session and feedback screens - has a friendly, colourful look
instead of a plain white page. Colours, backgrounds and shapes form one consistent style that
matches Fidgy, so the app is pleasant to open every day. Text stays easy to read.

**Why this priority**: the avatar is the heart of the feature; a colourful style makes the
whole app feel finished and inviting, but it does not change how the app works.

**Independent Test**: open every screen on the iPhone and confirm none of them is a plain white
page, all of them share the same colourful style, and all text is easy to read.

**Acceptance Scenarios**:

```gherkin
Scenario: Every screen has the colourful style
  Given the app is open
  When the user goes through the passcode, start, session and feedback screens
  Then no screen is a plain white page
  And all screens share the same colour style

Scenario: Text stays easy to read
  Given any screen of the app
  When the user reads its text
  Then all text is clearly readable against its background

Scenario: Mistakes and corrections stay easy to tell apart
  Given the feedback screen shows mistakes
  When the user looks at a mistake
  Then the original phrase and the corrected phrase are still clearly different

Scenario: Fidgy is the centre of the greeting screens
  Given the user opens the passcode or the start screen on the iPhone
  When the screen appears
  Then Fidgy is shown large in a round, colourful frame
  And his speech bubble and the controls are below him without scrolling

Scenario: Fidgy fills the session screen
  Given a conversation is in progress on the iPhone
  When the user looks at the screen
  Then Fidgy is shown across the full width of the screen, fading into the background
  And the time bar and the End button are on a panel at the bottom without scrolling

Scenario: The background is lively but calm
  Given any screen of the app
  When the user looks at the background
  Then it shows soft colourful shapes and small bubbles instead of a plain colour
  And when the phone is set to reduce motion, the background does not move
```

### Edge Cases

- The phone is set to reduce motion: the partner still blinks and his mouth still shows when he
  is speaking, but extra idle movements are minimal.
- The partner is interrupted by the user: his mouth stops together with his voice.
- The connection is lost or the session ends early: the partner stops moving his mouth and the
  app moves on as before (feature 001 behaviour).
- While the session is connecting: the partner is already visible, in a calm waiting pose.
- A slower phone: if animation would affect voice quality, the voice wins - the conversation must
  never stutter because of the avatar.
- Small screen or the phone turned sideways: the partner, the time bar and the End button all stay
  visible without scrolling.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: During a session the app MUST show an illustrated, cartoon-style young man with
  blond hair as the partner, from the moment the session screen appears until it ends.
- **FR-002**: The partner MUST look alive while idle: blink at least once every 10 seconds and
  move slightly.
- **FR-003**: The partner's mouth MUST move while his voice is heard and MUST close within
  half a second after his voice stops (including when the user interrupts him).
- **FR-004**: While the user is speaking, the partner MUST show a listening look and his mouth
  MUST NOT move.
- **FR-005**: The partner's look (hair, face, eyes, clothes, accessories) MUST be changeable in one
  place without changing any other behaviour, so it can later be adjusted to resemble the owner.
- **FR-006**: The partner MUST be called "Fidgy": he introduces himself by this name in his
  greeting and gives this name when asked.
- **FR-007**: The name "Fidgy" MUST be shown near the partner on the session screen.
- **FR-008**: The partner MUST speak with a male voice, the same voice in every session.
- **FR-009**: The countdown timer with numbers MUST be replaced by a time bar that is full at the
  start and shrinks steadily until the end of the planned session time.
- **FR-010**: The time bar MUST change its look when the wrap-up time is reached.
- **FR-011**: Session length, wrap-up and end behaviour MUST stay as defined in feature 001.
- **FR-012**: The avatar and the time bar MUST work without any paid service and MUST NOT reduce
  the quality or timing of the partner's voice.
- **FR-013**: When the phone is set to reduce motion, idle movements MUST be minimal; blinking and
  the speaking mouth remain.
- **FR-014**: Between the end of the user's turn and the start of the partner's reply, the
  partner MUST show a thinking look.
- **FR-015**: In the transcript on the feedback screen, the partner's turns MUST be labelled
  "Fidgy" instead of "Partner"; the rest of the feedback screen is unchanged.
- **FR-016**: The start screen MUST show Fidgy already animated (idle movements and blinking) and
  greeting the user with a friendly wave; the illustration therefore shows at least his head,
  shoulders and one arm. No sound plays before the user taps Start.
- **FR-017**: All screens (passcode, start, session, feedback) MUST use one consistent,
  colourful style that matches Fidgy; no screen may be a plain white page.
- **FR-018**: All text MUST keep enough contrast with its background to be easily readable
  (at least the common accessibility level for normal text).
- **FR-019**: The style's colours MUST be changeable in one place, like the partner's look
  (FR-005).
- **FR-020**: The passcode screen MUST show Fidgy animated and waving like on the start screen,
  with a speech bubble asking the user to enter the passcode to talk with him. On the start
  screen the existing invitation text is shown in the same kind of speech bubble.
- **FR-021**: On the passcode and start screens Fidgy MUST be the main element: shown large
  (most of the screen width on a phone) in a round, colourful frame, with the speech bubble and
  controls below him.
- **FR-022**: On the session screen Fidgy MUST be shown across the full width of the screen and
  fade into the background; the session status, time bar, hint and buttons MUST sit on a panel at
  the bottom of the screen.
- **FR-023**: The background of every screen MUST show soft colourful shapes and small floating
  bubbles in the style's colours instead of a plain colour or a white window; with reduce motion
  set it MUST stay still (FR-013).
- **FR-024**: At the larger size Fidgy MUST still look sharp on the iPhone (no visible blur or
  pixels) and the screens of FR-021 and FR-022 MUST fit a 375 px wide phone without scrolling.

### Key Entities

- **Partner Character**: who the user talks to. Attributes: name ("Fidgy"), voice (male, fixed),
  look (hair, face, eyes, clothes, accessories - changeable in one place).
- **Partner State**: what the avatar shows at a moment: waiting (connecting), idle, listening,
  thinking (user finished, reply not started yet), speaking.
- **Time Indicator**: share of the planned session time that is left (from full to empty) and
  whether the wrap-up time has been reached.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In 9 of 10 checks the owner judges that the partner's mouth movement matches when
  his voice starts and stops.
- **SC-002**: During a full 5-minute session on the owner's iPhone, the partner's voice has no
  audible stutters or gaps caused by the avatar.
- **SC-003**: In 10 of 10 sessions the partner introduces himself as Fidgy and speaks with a male
  voice.
- **SC-004**: At any moment of a session the owner can tell from the bar alone, within one minute,
  how much time is left.
- **SC-005**: After one week of use the owner rates the session screen as calmer than the
  countdown version.
- **SC-006**: The owner rates every screen as "pleasant to look at" and none as "plain".
- **SC-007**: On the iPhone the owner judges Fidgy as the main thing on the passcode, start and
  session screens, and sharp at that size.

## Assumptions

- The avatar is an illustration in a stylised 3D animated-film look (still images, not video and
  not a photo). Fidgy is a man aged 25-30 with messy blond hair falling onto his forehead, green-blue
  eyes, light stubble, an athletic build and a burgundy hoodie. Matching the owner's appearance
  from a photo is a later change of the look only.
- "Mouth moves in time with the voice" means the mouth opens more when the voice is louder; exact
  mouth shapes for individual sounds are out of scope.
- The time bar shows no numbers at all; roughly reading the remaining time from the bar is
  enough, and the bar's change at wrap-up warns that the end is near.
- One fixed male voice is chosen during planning; the user cannot change it.
- The colour mood is "playful violet": violet as the main colour with pink accents; fun and
  modern, like a game app. Exact colours are chosen during planning (FR-017 to FR-019).
- The wave is used only as a greeting on the start screen; the goodbye at the end of the session
  looks like normal speaking (no farewell gesture).
- The partner's other behaviour (B1 level, leading the conversation, no corrections during the
  talk) stays as in feature 001; only his name and voice change.
- All screens get the new colourful style (FR-017). Their content and controls stay the same,
  except for the "Fidgy" label in the transcript (FR-015) and the greeting Fidgy with a speech
  bubble on the passcode and start screens (FR-016, FR-020), and the larger Fidgy layouts
  (FR-021, FR-022).
- The same phones and browsers as in feature 001 are supported (iPhone Safari first, desktop
  Chrome/Edge for testing).

## Clarifications

### Session 2026-12-12

- Q: What should the avatar show between the end of the user's turn and the start of the
  partner's reply? → A: A separate thinking look until he starts speaking (FR-014).
- Q: Should the transcript on the feedback screen label the partner "Fidgy" instead of
  "Partner"? → A: Yes; only that label changes on the feedback screen (FR-015).
- Q: Should Fidgy be visible on the start screen before the conversation starts? → A: Yes,
  already animated, waving in greeting (FR-016).
- Q: Should Fidgy also wave goodbye when he ends the conversation? → A: No; the goodbye looks
  like normal speaking.
- Change request after clarification (owner): the whole app, not only the avatar, should look
  colourful and interesting instead of a plain white page. → A: Added User Story 4 and FR-017 to
  FR-019; the visual style of the passcode and feedback screens is now in scope (their content
  and controls are not).
- Q: Which colour mood should the app have (warm and sunny, fresh ocean, playful violet)? →
  A: Playful violet - violet with pink accents.
- Q: What should Fidgy look like (owner review during implementation)? → A: Stylised 3D
  animated-film look instead of a flat drawing; a man aged 25-30, messy blond hair, green-blue
  eyes, light stubble, athletic build, burgundy hoodie (see Assumptions and research R5).
- Q: Should Fidgy also appear on the passcode screen (owner idea after the first test)? → A: Yes,
  waving, with a speech bubble asking for the passcode; the start screen invitation uses the same
  bubble (FR-020).
- Q: Should Fidgy be larger and the background more interesting (owner idea after a proof of
  concept with two layouts)? → A: Yes; greeting screens use the "stage" layout (large round
  portrait), the session screen uses the "hero" layout (full width, fading into the background),
  and all screens get a lively background instead of a white window (FR-021 to FR-024, SC-007).

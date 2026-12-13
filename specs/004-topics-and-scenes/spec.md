# Feature Specification: Topics and Scenes

**Feature Branch**: `feature/004-topics-and-scenes`

**Created**: 2026-12-13

**Status**: Draft

**Input**: User description: "Topics and scenes. Conversations feel the same every time: Fidgy
mostly asks what the user did today. Before a session the user chooses what to talk about: 'Free
chat' (everyday small talk, but Fidgy starts from a different angle each time), 'Surprise me'
(Fidgy picks a topic or a scene and announces it), one of about 8 ready topics (e.g. travel, food,
films, work, sport, music, childhood, future plans) where Fidgy leads the talk around that topic,
or one of about 8 role-play scenes (e.g. restaurant, doctor, job interview, airport, hotel, shop,
asking the way, planning a party) where Fidgy plays a role and the user plays themselves. The
chosen topic is visible during the session. The app remembers the last choice. Level stays B1,
Fidgy still never corrects mistakes during the talk, session length, wrap-up and feedback stay
unchanged. Must stay free. Out of scope: user-defined topics, Fidgy remembering past conversations
(next feature), changing level or session length."

*Scope was later extended: choosing the session length (3, 5 or 10 minutes), a friendlier
picker instead of a plain drop-down list, and Fidgy keeping the conversation going until the end -
see Clarifications.*

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Talk about a chosen topic (Priority: P1)

On the start screen the user picks a topic, for example "Travel". Fidgy opens the conversation
about that topic and keeps the talk around it, asking questions from different sides of it.

**Why this priority**: this is the main fix for "every conversation is the same".

**Independent Test**: choose a topic, start a session and confirm Fidgy's first question and most
of the conversation are about that topic.

**Acceptance Scenarios**:

```gherkin
Scenario: The user picks a topic
  Given the user is on the start screen
  When they tap the card that shows the current choice
  Then a panel opens with "Free chat", "Surprise me", a group of topics and a group of role-play
    scenes, each shown as a bubble with an icon
  And tapping a bubble selects it, closes the panel and shows it on the card

Scenario: Fidgy talks about the chosen topic
  Given the user has chosen the topic "Travel"
  When they start a session
  Then Fidgy greets them and his first question is about travel
  And the conversation stays mostly about travel

Scenario: The topic is shown during the session
  Given the user has started a session with the topic "Travel"
  When the session screen is shown
  Then the name of the topic is visible on the screen
```

---

### User Story 2 - Practise a real-life scene (Priority: P2)

The user picks a role-play scene, for example "At a restaurant". Fidgy briefly sets the scene,
says who he plays (the waiter) and who the user plays (a guest), and then acts the scene.

**Why this priority**: role-plays train the phrases needed in real situations, which free talk
does not.

**Independent Test**: choose a scene, start a session and confirm Fidgy introduces the roles and
stays in his role.

**Acceptance Scenarios**:

```gherkin
Scenario: Fidgy sets the scene
  Given the user has chosen the scene "At a restaurant"
  When they start a session
  Then Fidgy greets them as Fidgy
  And explains in one or two sentences that he is the waiter and the user is a guest
  And starts the scene in his role

Scenario: Fidgy stays in his role
  Given a role-play scene is running
  When the user answers as their character
  Then Fidgy answers as his character
  And he still does not correct the user's mistakes

Scenario: The user leaves the scene
  Given a role-play scene is running
  When the user says they do not understand or asks Fidgy something outside the scene
  Then Fidgy helps in simple English and then goes back to the scene

Scenario: The scene lasts the whole session
  Given the user has chosen the scene "At a hotel reception" and 3 minutes
  When the check-in is done after one minute
  Then Fidgy moves on to the next part of the scene with a new question
  And he keeps asking until he gets the message that time is almost up
  And he does not say goodbye before that

Scenario: Fidgy breaks the silence
  Given a session is running
  When neither the user nor Fidgy has spoken for about 10 seconds
  Then Fidgy speaks again with a new, simple question
```

---

### User Story 3 - Varied free chat and "Surprise me" (Priority: P3)

"Free chat" stays everyday small talk, but Fidgy starts from a different angle each time instead
of always asking about the user's day. "Surprise me" lets Fidgy pick any topic or scene; he says
what it is at the start and the screen shows it.

**Why this priority**: free chat is the default choice, so it must not be repetitive either;
"Surprise me" is for days when the user does not want to choose.

**Independent Test**: start three free chats and confirm the opening questions differ; start
"Surprise me" and confirm the chosen topic is announced and shown.

**Acceptance Scenarios**:

```gherkin
Scenario: Free chat opens differently each time
  Given the user has chosen "Free chat"
  When they start three sessions one after another
  Then Fidgy's opening question is different in each session
  And not every session starts with a question about the user's day

Scenario: Surprise me
  Given the user has chosen "Surprise me"
  When they start a session
  Then Fidgy says which topic or scene he has chosen
  And the name of the chosen topic or scene is shown on the session screen
```

---

### User Story 4 - The app remembers my choice (Priority: P4)

The next time the user opens the start screen, the choice from last time is already selected.

**Why this priority**: a small convenience; useful when the user practises the same scene for a
few days.

**Independent Test**: choose a scene, finish a session, close and reopen the app, unlock, and
confirm the same scene is selected.

**Acceptance Scenarios**:

```gherkin
Scenario: The last choice is preselected
  Given the user chose "At the doctor's" in their last session
  When they open the app again and reach the start screen
  Then "At the doctor's" is already selected

Scenario: First use
  Given the user has never chosen a topic on this device
  When they reach the start screen
  Then "Free chat" is selected
```

---

### User Story 5 - Choose how long to talk (Priority: P5)

Under the topic the user sees three bubbles: 3 min, 5 min and 10 min. 5 min is highlighted
every time the app is opened. One tap selects another length, and the session, the time bar
and Fidgy's goodbye follow it.

**Why this priority**: a 3-minute session is enough for a quick practice or a test of the app and
uses fewer AI tokens; 10 minutes gives room for a longer talk or a role-play.

**Independent Test**: choose 3 min, start a session and confirm Fidgy says goodbye shortly before
3 minutes and the session ends; reopen the start screen and confirm 5 min is selected again.

**Acceptance Scenarios**:

```gherkin
Scenario: 5 minutes is the default
  Given the user reaches the start screen
  Then three length bubbles "3 min", "5 min" and "10 min" are shown under the topic
  And "5 min" is highlighted

Scenario: A shorter session
  Given the user has selected "3 min"
  When they start a session
  Then the time bar runs out in 3 minutes
  And Fidgy says goodbye shortly before the end
  And the session ends and feedback is shown as usual

Scenario: A longer session
  Given the user has selected "10 min"
  When they start a session
  Then the time bar runs out in 10 minutes and the session ends as usual

Scenario: The length is not remembered between visits
  Given the user chose "10 min" in their last session
  When they open the app again and reach the start screen
  Then "5 min" is highlighted
```

---

### Edge Cases

- **A remembered choice no longer exists** (a topic was removed in a later version): "Free chat"
  is selected instead.
- **An unknown choice reaches the server** (old app version or a changed request): the session is
  refused with a clear message, and no AI usage happens.
- **Surprise me** picks only from the ready topics and scenes; it never invents its own.
- **The user wants to change the topic mid-session**: Fidgy may follow the user for a moment, then
  gently returns to the chosen topic; the session is not restarted.
- **Wrap-up in a role-play**: when time is almost up, Fidgy ends the scene with a short, friendly
  goodbye, as today.
- **An unknown length reaches the server**: the session is refused with a clear message, and no
  AI usage happens.
- **Small phones**: the start screen with the topic card, the length bubbles, the talk-mode
  bubbles and the Start button fits without scrolling (FR-017).
- **Fidgy finishes too early**: if a topic or scene seems "done" before the time is up, Fidgy
  continues with the next part, a small complication or a related question - he never ends the
  conversation before the wrap-up message.
- **Long silence**: when neither side has spoken for about 10 seconds (the user is thinking or
  Fidgy has stopped), Fidgy asks a new simple question; while the user is speaking or Fidgy is
  answering, nothing is sent. In Button mode nothing is sent while the user holds the turn.
- **Feedback** works the same for every choice; mistakes made while playing a character are
  reported like any other mistakes.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The start screen MUST let the user choose exactly one of: "Free chat", "Surprise
  me", one of the ready topics, or one of the ready role-play scenes, grouped so topics and scenes
  are easy to tell apart.
- **FR-002**: The app MUST offer at least 8 ready topics: travel, food and cooking, films and
  series, work and studies, sport and health, music, childhood memories, future plans.
- **FR-003**: The app MUST offer at least 8 role-play scenes: at a restaurant, at the doctor's,
  a job interview, at the airport, at a hotel reception, in a clothes shop, asking the way,
  planning a party with a friend. Each scene names Fidgy's role and the user's role.
- **FR-004**: With a topic chosen, Fidgy MUST open the conversation with a question about that
  topic and keep the conversation mostly on it, exploring different sides of it.
- **FR-005**: With a scene chosen, Fidgy MUST first greet the user as Fidgy, explain both roles in
  one or two simple sentences, then play his role until the end of the session; if the user
  steps out of the scene, Fidgy helps briefly and returns to it.
- **FR-006**: With "Free chat" chosen, Fidgy MUST open with a question from a randomly chosen
  everyday angle, so consecutive sessions do not start the same way; small talk about the user's
  day is only one of the angles.
- **FR-007**: With "Surprise me" chosen, one ready topic or scene MUST be chosen at random; Fidgy
  announces it at the start, and the session screen shows its name.
- **FR-008**: The session screen MUST show the name of the topic or scene in use for the whole
  session.
- **FR-009**: The app MUST remember the last choice on the device and preselect it; with no
  remembered choice, or an unknown one, "Free chat" is preselected.
- **FR-010**: The server MUST accept only choices from its own list; the topic and scene
  instructions MUST stay on the server, so the browser cannot change Fidgy's rules (as in
  feature 001).
- **FR-011**: For every choice, the existing rules MUST hold: B1 English, Fidgy never corrects
  mistakes during the talk, never switches to Polish, the same session length, wrap-up and
  feedback.
- **FR-012**: The feature MUST NOT add paid services or extra AI calls per session.
- **FR-013**: The start screen MUST offer the session lengths 3, 5 and 10 minutes as three
  tappable bubbles, exactly one highlighted; 5 minutes MUST be highlighted every time the app is
  opened (the length is not remembered between visits; within one visit the last selection stays).
- **FR-014**: The chosen length MUST drive that session's time bar, the goodbye request (20 seconds
  before the end, as today) and the hard stop (30 seconds after the end, as today); Fidgy MUST be
  told how long the session lasts.
- **FR-015**: The server MUST accept only lengths from its own list; any other value is refused
  before any AI usage.
- **FR-016**: The conversation choice MUST be shown as a card with the choice's icon, name and,
  for scenes, the roles; tapping it MUST open a panel with every choice as a bubble with an icon,
  grouped into Talk, Topics and Role-plays. The talk mode (Automatic / Button) MUST be shown as
  bubbles in the same style, with a one-line explanation of the selected mode.
- **FR-018**: Fidgy MUST lead the conversation for the whole session: every turn of his ends with
  a question or a clear prompt for the learner, and he MUST NOT say goodbye or close the topic before
  the wrap-up message; when a topic or scene runs out, he continues with its next part, a small
  complication or a related question.
- **FR-019**: Each scene MUST have about 5 or 6 ordered steps (e.g. for the hotel: check-in, room
  wishes, breakfast and Wi-Fi, places nearby, a problem with the room, a taxi or check-out) that
  Fidgy works through one by one.
- **FR-020**: When neither the user nor Fidgy has spoken for about 10 seconds during an active
  session (not during the wrap-up), the app MUST ask Fidgy to continue with a new simple question;
  the text of that request stays on the server with the other prompts.
- **FR-017**: The start screen MUST fit without scrolling, with every control visible, on phone
  screens from 360 x 640 in portrait and on 812 x 375 in landscape.

### Key Entities

- **Conversation choice**: what the user picked on the start screen - Free chat, Surprise me, a
  topic or a scene.
- **Topic**: a theme for a conversation; has a name shown to the user and guidance for Fidgy.
- **Scene**: a role-play; has a name, Fidgy's role, the user's role and guidance for Fidgy.
- **Session length**: 3, 5 or 10 minutes; decides when Fidgy says goodbye and when the session
  ends.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The user picks a topic and starts a session in under 10 seconds.
- **SC-002**: In 8 of 10 topic sessions, Fidgy's first question is about the chosen topic.
- **SC-003**: In 8 of 10 scene sessions, Fidgy explains the roles in his first turn and is still
  in his role at the wrap-up.
- **SC-004**: Of 5 free chats in a row, at least 4 start with different opening questions.
- **SC-005**: After reopening the app, the last choice is preselected in 100 % of checks.
- **SC-006**: The number of AI calls per session and the monthly cost stay unchanged (zero cost).
- **SC-007**: Changing the length takes one tap; a 3-minute session ends with Fidgy's goodbye
  within 3 minutes 30 seconds in 3 of 3 checks.
- **SC-009**: In 3 of 3 scene sessions of 3 minutes, Fidgy is still asking questions in the last
  minute and the longest silence before the wrap-up is under 15 seconds.
- **SC-008**: The start screen does not scroll at 360 x 640, 375 x 667, 390 x 844, 412 x 915 and
  812 x 375, with any choice selected.

## Assumptions

- Topic and scene names are shown in English (the app's language); short and simple enough for
  B1.
- The lists are fixed in this version; changing them means editing one place in the code.
- "Free chat" stays the default, because it is the closest to today's behaviour.
- Remembering the last choice is per device; nothing is stored on the server.
- Fidgy remembering what the user said in earlier conversations is the next feature (005).
- A 10-minute session uses about twice the AI tokens of a 5-minute one; this stays within the free
  tier for one user, and 3 minutes is there for quick checks.
- Changing the English level stays out of scope.

## Clarifications

### Session 2026-12-13

- Q: The plain drop-down list for the topic looks raw and the start screen does not fit on some
  phones in the browser's device emulator - how should the choice look? → A: a card showing the
  current choice (icon, name, roles for scenes) that opens a panel of bubbles grouped into Talk,
  Topics and Role-plays; the talk mode also becomes bubbles; the screen must fit from 360 x 640
  (FR-016, FR-017).
- Q: Can the session length be chosen too (5 minutes is long for testing and uses tokens)? → A:
  yes, in this feature: three bubbles 3 / 5 / 10 min under the topic, 5 min highlighted every time
  the app is opened, not remembered between visits (User Story 5, FR-013 to FR-015).
- Q: In a 3-minute hotel scene Fidgy finished the check-in after a minute, wished a nice day and
  went silent - how should a teacher behave? → A: he must keep the learner talking until the end:
  questions in every turn, no goodbye before the wrap-up, scenes made of several steps, and the
  app nudges him after about 10 seconds of silence (FR-018 to FR-020).

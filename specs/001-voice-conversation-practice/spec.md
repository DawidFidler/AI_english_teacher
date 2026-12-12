# Feature Specification: Daily Voice Conversation Practice (MVP)

**Feature Branch**: `001-voice-conversation-practice` (spec directory; work happens on `main`)

**Created**: 2026-12-12

**Status**: Draft

**Input**: User description: "Daily voice conversation practice (MVP). The user (a Polish speaker,
English level B1) opens the app on a phone and taps Start. An AI conversation partner greets them
and starts a spoken English conversation about everyday topics (their day, hobbies, films, plans).
The partner leads: asks open questions, reacts to answers, asks follow-ups, keeps language at B1
level, and does not correct the user during the conversation. The user simply speaks; the partner
answers by voice. The session lasts about 5 minutes (user can end earlier with an End button;
partner wraps up politely when time is up). After the session the user sees a feedback screen: a
list of their mistakes (what they said, corrected version, short simple explanation), notes on
pronunciation problems the partner noticed, and 2-3 short tips for next time. Show a visible
transcript of the conversation on the feedback screen. Out of scope for this feature: animated
avatar, saving history between sessions, accounts/login, choosing topics or level, multiple users.
Single personal user, used for 5-10 minutes a day."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Have a short spoken conversation (Priority: P1)

The user opens the app on their phone, taps Start and talks in English with an AI conversation
partner for about 5 minutes. The partner speaks first, asks about everyday topics (the user's day,
hobbies, films, plans), reacts to what the user says and keeps the conversation going with
follow-up questions. The partner uses simple, B1-level language and does not interrupt to correct
mistakes. When about 5 minutes have passed, the partner closes the conversation politely. The user
can also end the conversation earlier.

**Why this priority**: speaking practice is the core value of the app. Without it there is
nothing to give feedback on.

**Independent Test**: open the app on a phone, tap Start, talk for 5 minutes, confirm the partner
leads the conversation and ends it politely. Delivers value on its own as daily speaking practice.

**Acceptance Scenarios**:

```gherkin
Scenario: Partner starts the conversation
  Given the app is open
  And no session is running
  When the user taps Start
  Then within a few seconds the partner greets the user by voice
  And the partner asks a first open question

Scenario: Partner replies to the user
  Given a session is running
  When the user finishes speaking
  Then the partner replies by voice
  And the reply reacts to what the user said or asks a related follow-up question

Scenario: Partner does not correct mistakes during the conversation
  Given a session is running
  And the user makes a grammar mistake
  When the partner replies
  Then the partner does not point out or correct the mistake

Scenario: Session ends when time is up
  Given a session has been running for about 5 minutes
  When the time limit is reached
  Then the partner says a short, polite goodbye
  And the session ends

Scenario: User ends the session early
  Given a session is running
  When the user taps End
  Then the session ends within a few seconds
  And the app does not wait for the time limit

Scenario: User sees session status
  Given a session is running
  When the user looks at the screen
  Then they can see that the session is active
  And they can see how much time is left

Scenario: Short thinking pause does not trigger a reply
  Given a session is running in automatic talk mode
  And the user is speaking
  When the user pauses for about 1 second to think
  And continues speaking
  Then the partner does not start replying during the pause

Scenario: Partner replies after the user has finished
  Given a session is running in automatic talk mode
  When the user stops speaking for about 2 seconds
  Then the partner starts replying

Scenario: User chooses button talk mode
  Given the start screen is shown
  When the user selects button talk mode
  And taps Start
  Then the session starts in button talk mode

Scenario: Long pause does not trigger a reply in button talk mode
  Given a session is running in button talk mode
  And the user has tapped "Speak"
  When the user is silent for 10 seconds
  Then the partner does not reply

Scenario: Partner replies after "Done" in button talk mode
  Given a session is running in button talk mode
  And the user has tapped "Speak" and said something
  When the user taps "Done"
  Then the partner replies

Scenario: User interrupts the partner in button talk mode
  Given a session is running in button talk mode
  And the partner is speaking
  When the user taps "Speak"
  Then the partner stops speaking
```

---

### User Story 2 - Review feedback after the conversation (Priority: P2)

Right after the conversation ends, the user sees a feedback screen. It lists the mistakes the user
made (what they said, a corrected version and a short, simple explanation), notes on pronunciation
problems the partner noticed, 2-3 short tips for next time, and the full transcript of the
conversation.

**Why this priority**: feedback turns a conversation into learning, but it depends on Story 1.

**Independent Test**: finish a session in which the user deliberately makes 2-3 known mistakes
(e.g. "I go to cinema yesterday") and confirm they appear on the feedback screen with corrections.

**Acceptance Scenarios**:

```gherkin
Scenario: Feedback screen appears after the session
  Given a session has just ended by the time limit or by End
  When the feedback is ready
  Then the feedback screen is shown automatically

Scenario: Mistakes are listed with corrections
  Given the user made mistakes during the session
  When the feedback screen is shown
  Then each listed mistake shows the original phrase
  And it shows a corrected version
  And it shows a short explanation

Scenario: Pronunciation notes are listed
  Given the partner noticed pronunciation problems
  When the feedback screen is shown
  Then it lists the affected words or phrases
  And each one has a short note

Scenario: Tips for next time are shown
  Given any finished session
  When the feedback screen is shown
  Then it contains 2-3 short tips for the next session

Scenario: Transcript is shown
  Given any finished session
  When the feedback screen is shown
  Then it contains the full transcript
  And each turn is labelled as the user or the partner

Scenario: Punctuation guessed by the transcript is not a mistake
  Given the user paused to think in the middle of a sentence
  And the transcript shows a full stop at that pause
  When the feedback screen is shown
  Then that full stop is not listed as a mistake

Scenario: No mistakes were made
  Given the user made no mistakes
  When the feedback screen is shown
  Then it clearly says there were no mistakes
  And no empty list is shown

Scenario: Start a new conversation
  Given the feedback screen is shown
  When the user taps "New conversation"
  Then the start screen is shown
```

---

### User Story 3 - Unlock the app with a passcode (Priority: P3)

Every time the user opens the app, they enter a short personal passcode before they can start a
conversation. The passcode is not remembered on the device. Strangers who find the link cannot
start a conversation, and repeated guessing is slowed down.

**Why this priority**: protects the owner's free usage limits, but the app is usable for testing
without it.

**Independent Test**: open the link, confirm a passcode is required, enter a wrong code
(rejected), enter the right code (start screen), close and reopen the page (prompt shown again),
enter wrong codes several times in a row (temporarily blocked).

**Acceptance Scenarios**:

```gherkin
Scenario: Passcode is required when the app is opened
  Given the app is closed
  When the user opens the app
  Then a passcode prompt is shown instead of the Start action

Scenario: Wrong passcode is rejected
  Given the passcode prompt is shown
  When the user enters a wrong passcode
  Then a clear error is shown
  And no session can start

Scenario: Correct passcode unlocks the app
  Given the passcode prompt is shown
  When the user enters the correct passcode
  Then the start screen is shown

Scenario: Passcode is required again after reopening
  Given the user unlocked the app earlier
  When the user closes the app
  And opens it again
  Then the passcode prompt is shown again

Scenario: Repeated wrong attempts are temporarily blocked
  Given the user entered a wrong passcode 5 times in a row
  When the user enters another passcode
  Then the attempt is refused
  And a message says to try again in a few minutes
```

### Edge Cases

- The user denies microphone access: the app explains that the microphone is required and how to
  allow it; no session starts.
- The internet connection drops during a session: the session ends, the user is told what
  happened, and feedback is shown for the part already spoken (if any).
- The user stays silent for a long time: the partner gently prompts the user (e.g. asks again or
  asks a simpler question).
- The user speaks Polish or mixes languages: the partner kindly continues in English and may
  rephrase the question more simply.
- The user ends the session within the first few seconds (almost nothing said): the feedback
  screen says there was not enough speech to analyse.
- The daily free usage limit of an external service is reached: the user sees a clear message
  that practice is unavailable for now and can try later.
- The user locks the phone or switches apps during a session: the session ends and feedback is
  shown for what was said.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The app MUST show a start screen with a single Start action.
- **FR-002**: Audio (microphone and voice playback) MUST start only after the user taps Start.
- **FR-003**: The partner MUST speak first: a greeting followed by an open question about an
  everyday topic.
- **FR-004**: The partner MUST reply by voice to each user utterance, reacting to its content and
  usually asking a follow-up question.
- **FR-005**: The partner MUST use vocabulary and sentence structures suitable for a B1 learner.
- **FR-006**: The partner MUST NOT correct the user's mistakes during the conversation.
- **FR-007**: The session MUST end automatically after about 5 minutes (target 5:00, partner
  allowed to finish its last sentence), with a short polite goodbye from the partner.
- **FR-008**: The user MUST be able to end the session at any time with an End action.
- **FR-009**: During the session the screen MUST show that the session is active and the
  remaining time.
- **FR-010**: The app MUST keep a transcript of the whole session (user and partner turns).
- **FR-011**: After the session the app MUST show a feedback screen containing: mistakes (original
  phrase, corrected version, short explanation), pronunciation notes, 2-3 tips and the transcript.
- **FR-012**: Each explanation and tip on the feedback screen MUST be written in simple
  (B1-level) English, followed by a short Polish translation.
- **FR-013**: The app MUST show clear, friendly messages for: microphone access denied, connection
  lost, and service limit reached.
- **FR-014**: Access to the app MUST be protected by a simple personal passcode, entered every
  time the app is opened. Without a valid passcode no session can start and no AI usage is
  consumed.
- **FR-015**: The app MUST NOT store sessions, transcripts or feedback after the page is closed
  (no history in this feature).
- **FR-016**: The passcode MUST NOT be stored on the device, and its value MUST NOT appear in the
  app's page code, in the repository or in this specification; it is checked outside the user's
  device.
- **FR-017**: After 5 wrong passcode attempts in a row, further attempts MUST be refused for a
  few minutes (target: 5 minutes).
- **FR-018**: The user MUST be able to choose a talk mode on the start screen before each
  session: **automatic** (default) or **button**.
- **FR-019**: In automatic talk mode the partner MUST NOT start replying during a pause shorter
  than about 2 seconds (target: 2 seconds, adjustable without changing the spec).
- **FR-020**: In button talk mode the user taps "Speak" before talking and "Done" after
  talking; the partner MUST reply only after "Done", however long the user's pauses are.
  Tapping "Speak" while the partner is talking MUST stop the partner.
- **FR-021**: Feedback MUST judge only the words and grammar the user said. Punctuation,
  capital letters and sentence breaks in the transcript are added automatically and MUST NOT be
  reported as the user's mistakes.

### Key Entities

- **Conversation Session**: one practice conversation; start time, end time, how it ended (time
  limit, End action, error), transcript.
- **Transcript Turn**: one utterance; speaker (user or partner), text, order in the conversation.
- **Feedback Report**: the result of analysing one session; list of mistakes, list of
  pronunciation notes, list of tips.
- **Mistake**: original phrase, corrected phrase, short explanation.
- **Pronunciation Note**: word or phrase, short description of the problem.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: From tapping Start, the user hears the partner's greeting within 5 seconds.
- **SC-002**: After the user finishes speaking, the partner starts replying within 2 seconds in
  at least 9 of 10 turns.
- **SC-003**: The user can complete a full 5-minute session on an iPhone without the session
  breaking, in at least 9 of 10 attempts.
- **SC-004**: The feedback screen appears within 15 seconds after the session ends.
- **SC-005**: In a test session with 3 deliberately made, common grammar mistakes, at least 2 of
  them appear on the feedback screen with a correct correction.
- **SC-006**: Running the app for 10 minutes a day for a month costs nothing.
- **SC-007**: The user (owner) rates the conversation as "natural enough to practise with" after
  one week of daily use.
- **SC-008**: In automatic talk mode, thinking pauses of about 1 second do not trigger a reply
  in at least 9 of 10 tries.

## Assumptions

- Single user (the owner); no accounts or login in this feature.
- The main device is an iPhone with Safari; a desktop browser is used for development testing.
- The user has a stable internet connection during practice.
- English variant used by the partner: general/neutral English; both British and American
  spelling and pronunciation are accepted.
- Topics are chosen by the partner from everyday subjects; the user cannot choose them yet.
- Level is fixed at B1 for this feature.
- Pronunciation notes are best-effort observations by the AI partner, not a precise
  sound-by-sound score.
- Free tiers of external services are enough for about 10 minutes of use per day.
- Out of scope: animated avatar, session history, accounts, topic or level selection, multiple
  users.

## Clarifications

### Session 2026-12-12

- Q: In which language should feedback explanations and tips be written? → A: Simple (B1)
  English followed by a short Polish translation.
- Q: How should the public link be protected? → A: A simple personal passcode, entered once per
  device and remembered.
- Q: Should the device remember the passcode? → A: No. The passcode is entered every time the
  app is opened (simpler and safer). Added a short lock-out after 5 wrong attempts (FR-016,
  FR-017); replaces the earlier "entered once per device" answer.
- Format change (owner request): acceptance scenarios rewritten as multi-line Gherkin blocks
  (Given / When / Then on separate lines). Behaviour unchanged.
- Change request after the first real conversation (owner): the partner started talking during
  short thinking pauses, which is unpleasant for weaker speakers. → A: Patient automatic mode
  (reply after about 2 s of silence) plus an optional button talk mode ("Speak" / "Done"),
  chosen on the start screen (FR-018 to FR-020, SC-008).
- Observation from a real conversation (owner): the transcript adds full stops at thinking pauses
  ("I needed to commute to my office. By train, ..."). → A: Keep the transcript as it is; the
  feedback ignores punctuation and capital letters (FR-021).

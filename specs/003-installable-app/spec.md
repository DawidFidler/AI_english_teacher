# Feature Specification: Installable App

**Feature Branch**: `feature/003-installable-app`

**Created**: 2026-12-12

**Status**: Draft

**Input**: User description: "Installable app (PWA). The owner can add the app to the iPhone home
screen and open it like a normal app: own icon (Fidgy), own name, full screen without the browser
address bar, and a matching colour of the status bar. Everything that works in the browser
(passcode, voice conversation, feedback) must keep working when opened from the home screen icon.
After an app update the installed app shows the new version without reinstalling. The repo includes
a short guide (English, per project rules) explaining how to install the app on the iPhone. Must
stay free. Out of scope: push notifications and daily reminders (a later feature), offline
conversation, App Store / native app, Android-specific install prompts."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Open the app from the home screen like a normal app (Priority: P1)

The owner adds the app to the iPhone home screen once. From then on they tap Fidgy's icon and the
app opens on the full screen, with no browser address bar or toolbar, like an app from the App
Store.

**Why this priority**: this is the whole point of the feature: starting practice with one tap,
without opening the browser and finding the link.

**Independent Test**: on the iPhone, add the app to the home screen, then open it from the icon
and confirm the icon, the name and the full-screen look.

**Acceptance Scenarios**:

```gherkin
Scenario: The app is added to the home screen
  Given the owner has opened the app in Safari on the iPhone
  When they choose "Add to Home Screen" in the Share menu
  Then the suggested name is "Fidgy"
  And the preview shows Fidgy's icon
  And after confirming, the icon appears on the home screen

Scenario: The app opens full screen from the icon
  Given the app has been added to the home screen
  When the owner taps the icon
  Then the app opens on the passcode screen
  And no browser address bar or toolbar is visible
  And the status bar at the top matches the app's colours

Scenario: Nothing is hidden behind the notch or the home bar
  Given the app is open from the icon
  When the owner moves through the passcode, start, session and feedback screens
  Then no text or button is covered by the notch, the status bar or the home indicator
```

---

### User Story 2 - Practise from the installed app exactly as in the browser (Priority: P2)

Everything the owner can do in Safari works the same in the installed app: entering the passcode,
choosing the talk mode, talking with Fidgy using the microphone, and reading the feedback.

**Why this priority**: an icon is useless if the conversation does not work inside it.

**Independent Test**: from the home screen icon, run a full session (passcode, conversation of
about 5 minutes, feedback) and confirm that nothing behaves differently from Safari.

**Acceptance Scenarios**:

```gherkin
Scenario: A full session works from the icon
  Given the app is open from the home screen icon
  When the owner enters the passcode and starts a session
  And allows the microphone when asked
  Then Fidgy speaks and hears the owner as in Safari
  And at the end the feedback is shown in English and Polish

Scenario: No internet when the app is opened
  Given the iPhone has no internet connection
  When the owner opens the app from the icon
  Then a friendly message in the app's style says there is no connection
  And a "Try again" button reloads the app once the connection is back
```

---

### User Story 3 - Get updates without reinstalling (Priority: P3)

When a new version of the app is published, the owner just opens the installed app and sees the
new version. They never have to remove and add the icon again.

**Why this priority**: the app keeps growing feature by feature; reinstalling after each one would
be annoying and easy to forget.

**Independent Test**: publish a version with a small visible change, close the installed app
completely, open it from the icon and confirm the change is visible.

**Acceptance Scenarios**:

```gherkin
Scenario: A new version appears after reopening the app
  Given the app is installed on the home screen
  And a new version with a visible change has been published
  When the owner closes the app completely and opens it from the icon
  Then the new version is shown
  And the icon did not have to be removed or added again
```

---

### User Story 4 - Follow a short install guide (Priority: P4)

The repository has a short guide that explains step by step how to add the app to the iPhone home
screen, how to allow the microphone, how updates arrive and how to remove the app.

**Why this priority**: the steps in Safari are not obvious, and the guide lets the owner (or a
friend) install the app again later without help.

**Independent Test**: follow only the guide on the iPhone and finish the installation without
other help.

**Acceptance Scenarios**:

```gherkin
Scenario: The owner installs the app using only the guide
  Given the owner has the guide open
  When they follow its steps on the iPhone
  Then the app is on the home screen
  And it opens full screen from the icon
```

---

### Edge Cases

- **Server waking up**: the free host sleeps when unused, so the first launch after a break can
  take up to about a minute. During that time the screen shows the app's background colour, not a
  white page, and the app then opens normally.
- **No internet on launch**: covered by User Story 2; the owner sees a friendly message, not a
  blank page or a browser error.
- **Internet lost during a session**: behaves as in the browser today (the existing connection
  error message).
- **Microphone permission**: the iPhone may ask again for the microphone in the installed app even
  if it was already allowed in Safari; the guide says so.
- **Passcode**: the installed app asks for the passcode on each fresh start, as the browser does
  today; nothing is remembered on the phone.
- **App left in the background**: if the owner returns after a long time and the access has
  expired, the existing "session expired" message leads back to the passcode screen.
- **Desktop browser**: the app keeps working in Chrome/Edge on Windows as before; an install
  option offered by the desktop browser is allowed but not required.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The app MUST be installable on the iPhone home screen with Safari's "Add to Home
  Screen" option.
- **FR-002**: The home screen icon MUST show Fidgy's face on a background in the app's colours,
  look sharp on the iPhone home screen and have no transparent or black corners.
- **FR-003**: The suggested name under the icon MUST be "Fidgy"; the full name of the app is
  "AI English Teacher".
- **FR-004**: When opened from the icon, the app MUST run full screen, without the browser address
  bar or toolbar.
- **FR-005**: The status bar area MUST match the app's colours, and no content on any screen may be
  covered by the notch, the status bar or the home indicator.
- **FR-006**: Opening from the icon MUST always start at the app's first screen (passcode).
- **FR-007**: Passcode, talk-mode choice, voice conversation with the microphone, time bar, Fidgy's
  animations and feedback MUST work in the installed app the same as in Safari.
- **FR-008**: While the app is loading (including a sleeping server), the screen MUST show the
  app's background colour instead of a white page.
- **FR-009**: If there is no internet connection when the app is opened, it MUST show a friendly
  message in the app's style with a "Try again" button instead of a blank page or a browser error.
- **FR-010**: After a new version is published, a fresh start of the installed app MUST show the
  new version without removing or adding the icon again.
- **FR-011**: The installed app MUST NOT keep old copies of the app's screens or code that hide a
  newer version; only the no-connection message may be stored on the phone.
- **FR-012**: The repository MUST include a short English guide that explains how to add the app to
  the iPhone home screen, allow the microphone, get updates and remove the app.
- **FR-013**: The app MUST keep working in a desktop browser (Chrome/Edge on Windows) as before.
- **FR-014**: The feature MUST NOT add paid services, and no secret (API key, passcode) may appear
  in any new file.

### Key Entities

- **App identity**: the name ("AI English Teacher"), short name ("Fidgy"), icon and colours that
  the phone shows for the installed app.
- **No-connection message**: the only piece of the app kept on the phone, shown when the app is
  opened without internet.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Following only the guide, the owner adds the app to the home screen in under 1 minute.
- **SC-002**: On all four screens (passcode, start, session, feedback) opened from the icon, no
  browser address bar or toolbar is visible and no content is covered by the notch or home bar.
- **SC-003**: 3 out of 3 full sessions started from the home screen icon end with feedback, just as
  in Safari.
- **SC-004**: After a version with a visible change is published, the first fresh start of the
  installed app shows the change, with no reinstall.
- **SC-005**: With the phone in flight mode, opening the app from the icon shows the no-connection
  message within 3 seconds.
- **SC-006**: The monthly cost of the app stays at zero.

## Assumptions

- The owner uses a recent iPhone with a current iOS version and Safari.
- The app stays on the same free host and address; a new address would need a new icon.
- The icon is made from the existing Fidgy pictures from feature 002; no new artwork is needed.
- The passcode is entered on each fresh start, as in the browser; "remember me" is not part of
  this feature.
- Notifications and daily reminders are a later feature; this feature only prepares the app to be
  installed, which such reminders will need on the iPhone.
- Out of scope: offline conversation, App Store or native app, install prompts for Android.

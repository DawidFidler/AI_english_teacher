# UI Contract: Partner Look and Feel

No HTTP API changes: `/api/unlock`, `/api/live-token` and `/api/feedback` stay as in
[feature 001 contracts](../../001-voice-conversation-practice/contracts/api.md). The only server
change is inside the Live token: the locked config now contains the male voice (`LIVE_VOICE`).

This file fixes the contract between `index.html`, `theme.css`/`styles.css` and the JavaScript
modules, so the parts can change independently.

## DOM

| Element | Where | Purpose |
|---------|-------|---------|
| `<template id="fidgy-template">` | `index.html` | Fidgy's image layers and their positions (FR-005) |
| `#passcode-avatar` | passcode view | slot; avatar mounted with `greeting` on (FR-020) |
| `#start-avatar` | start view | slot; avatar mounted with `greeting` on (FR-016) |
| `.speech-bubble` | next to the greeting avatars | Fidgy's line on the passcode and start screens (FR-020) |
| `#session-avatar` | session view | slot; avatar mounted for the session (FR-001) |
| `.partner-name` | on the session avatar (`.hero-name` chip) | text "Fidgy" (FR-007) |
| `#time-bar` / `#time-bar-fill` | session view, replaces `#session-timer` | `role="progressbar"`, `aria-valuemin=0`, `aria-valuemax=100`, `aria-valuenow`, `aria-label="Time left"`; no visible numbers (FR-009) |
| `.backdrop` | first child of `<body>`, `aria-hidden` | lively background: `.blob` ×3 and `.bubble` ×9 (FR-023, research R7) |
| `.stage` | passcode and start views | greeting layout: `.ring` around the avatar slot, bubble and controls below (FR-021) |
| `.hero` / `.hero-panel` | session view | full-width avatar fading into the background / frosted panel with status, bar, hint, buttons (FR-022) |

## Layers inside `#fidgy-template` (research R5)

| Class | Image(s) in `img/fidgy/` | Shown when |
|-------|--------------------------|------------|
| `.fidgy-frame` | `base.jpg`, `wave-1.jpg`, `wave-2.jpg` | always; wave frames only during the greeting |
| `.fidgy-eyes` | `blink.jpg`, `thinking.jpg`, `listening.jpg` (one crop box) | blink moment, `thinking`, `listening` |
| `.fidgy-mouth` | `mouth-half.jpg`, `mouth-open.jpg` (one crop box) | `speaking`, by mouth level |

Each overlay is positioned with `--x`, `--y`, `--w`, `--h` in percent of the 640 px frame.

## Attributes and variables set by `avatar.js`

| Name | On | Values |
|------|----|--------|
| `data-state` | avatar root | `waiting`, `idle`, `listening`, `thinking`, `speaking` |
| `data-greeting` | avatar root | `true` on the start screen |
| `data-eyes` | avatar root | `open`, `blink`, `thinking`, `listening` |
| `data-mouth` | avatar root | `closed`, `half`, `open` |
| `data-wave` | avatar root | `0`, `1`, `2` (greeting frame) |

## `avatar.js` module API (used by `app.js`)

| Function | Meaning |
|----------|---------|
| `mountAvatar(slot, { greeting })` | clone the template into a slot; returns an avatar handle |
| `avatar.setState(state)` | switch state (`speaking` is decided internally from audio) |
| `avatar.attachAudio(engine)` | read the playback analyser and microphone level from `AudioEngine` |
| `avatar.userTurnEnded()` | user finished (transcription arrived or "Done") → `thinking` |
| `avatar.destroy()` | stop the animation loop |

## `AudioEngine` additions (`audio.js`)

| Member | Meaning |
|--------|---------|
| `outputAnalyser` | `AnalyserNode` between partner playback and speakers |
| `micLevel` | latest microphone RMS (0-1) from the capture frames |

## CSS variables (`theme.css`)

`--color-bg`, `--color-bg-end`, `--color-surface`, `--color-text`, `--color-text-muted`,
`--color-primary`, `--color-accent`, `--color-accent-strong`, `--color-danger`,
`--color-success` - values in [research R4](../research.md).

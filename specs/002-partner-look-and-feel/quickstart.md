# Quickstart: Partner Look and Feel

How to validate feature 002. Setup and run commands are the same as in
[feature 001 quickstart](../001-voice-conversation-practice/quickstart.md).

## 1. Automated tests

```powershell
uv run python -m pytest
```

Expected: all tests pass, including the new checks that the token config locks the male voice
and the partner prompt uses the name Fidgy.

## 2. Look (desktop, then iPhone)

1. Start the server, open the app. Passcode screen: violet style, no plain white page (US4).
2. Unlock. Start screen: Fidgy is visible, blinks, sways slightly and waves (FR-016). No sound.
3. Choose a talk mode, tap Start. While connecting Fidgy waits calmly; the time bar is full and
   no numbers are shown (US3).

## 3. Conversation

1. Fidgy greets you and says his name is Fidgy, in a male voice (US2).
2. While he talks his mouth moves with his voice and closes within half a second when he stops
   (US1). Interrupt him: his mouth stops with his voice.
3. While you talk he looks like he is listening, mouth still (FR-004).
4. When you finish, he shows a thinking look until he replies (FR-014).
5. Watch the bar: about half at 2:30, changes colour at wrap-up, empty at the end; the goodbye
   and the end work as before (US3).
6. Feedback screen: violet style, partner turns labelled "Fidgy" (FR-015), mistakes still clearly
   red/green (US4).

## 4. Accessibility and performance

1. iPhone: Settings → Accessibility → Motion → Reduce Motion on. Fidgy still blinks and his mouth
   moves, but he does not sway or wave (FR-013).
2. Full 5-minute session on the iPhone: no stutters in Fidgy's voice (SC-002).
3. Rotate the phone: avatar, bar and End button stay visible without scrolling.

## 5. Contrast

Contrast ratios are listed in [research R4](./research.md). If colours change, recheck that every
text colour reaches at least 4.5:1 on its background (FR-018).

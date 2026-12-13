# Quickstart: Validate Topics and Scenes

## Automated checks

```powershell
uv run python -m pytest -q
```

Expected: all tests pass, including `tests/test_topics.py`.

## Desktop (local, real Gemini key in `.env`)

1. Start the app as in the README and unlock.
2. Start screen: the topic card shows "Free chat"; tapping it opens the panel with bubbles in the
   groups Talk, Topics and Role-plays. "5 min" and "Automatic" are highlighted. In Chrome's device
   toolbar the screen does not scroll at 360 x 640, 375 x 667, 390 x 844, 412 x 915 and 812 x 375.
3. US1: choose **Travel** and start. Fidgy's first question is about travel; the session screen
   shows "Travel". End after a minute.
4. US2: choose **At a restaurant**. Fidgy greets you, explains he is the waiter and you are a
   guest, and stays in the role. Say "Sorry, I don't understand" once - he helps and goes back to
   the scene.
5. US3: start **Free chat** three times (end each after the first question) - three different
   openings. Start **Surprise me** - Fidgy says what he chose and the screen shows its name.
6. US4: reload the page, unlock - the last choice is selected.
7. US5: choose **3 min** and start - Fidgy says goodbye shortly before 3 minutes and feedback
   appears. Reload and unlock - **5 min** is highlighted again.

## iPhone (after merge, on Render)

Repeat steps 2-7 from the installed app; check the topic panel and that the start screen fits.

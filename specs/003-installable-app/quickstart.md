# Quickstart: Validate the Installable App

## Prerequisites

- Local run as in feature 001 (`.env` created by the owner), app at `http://localhost:8000`.
- For the iPhone: the merged version on Render (HTTPS is required for the service worker).

## Automated checks

```powershell
uv run python -m pytest -q
```

Expected: all tests pass, including `tests/test_pwa.py` (manifest fields, `/sw.js`,
`/offline.html` and icons served at the root with `no-cache`).

## Desktop (Chrome/Edge)

1. Open `http://localhost:8000`, press F12 and open **Application**.
2. **Manifest**: name "AI English Teacher", short name "Fidgy", display "standalone", icons shown,
   no errors.
3. **Service workers**: `/sw.js` is activated. **Cache storage**: only `fidgy-offline-v1` with
   the three offline files.
4. Tick **Offline** in the Network tab and reload: the "No internet connection" page appears.
   Untick it and press **Try again**: the passcode screen appears.
5. Run a short session as usual - nothing changed (FR-013).

## iPhone (after merge, on Render)

Follow `docs/install-on-iphone.md`, then check:

1. US1: icon and name "Fidgy" on the home screen; the app opens full screen on the passcode
   screen; the status bar is readable; nothing is under the notch or the home bar on all four
   screens.
2. US2: one full session (passcode, about 5 minutes, feedback); allow the microphone if asked.
   Then flight mode on, open the app: no-connection page within 3 s; flight mode off, Try again.
3. US3: after the next deploy with a visible change, close the app (swipe it away) and open it
   from the icon - the change is visible.
4. US4: the install took under a minute using only the guide.

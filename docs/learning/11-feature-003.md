# 11 - Feature 003: an installable app (PWA)

Feature 003 ("Installable app") lets the owner add the app to the iPhone home screen and start
it from Fidgy's icon, full screen, like an app from the App Store - without the App Store.

## What a PWA is

A **Progressive Web App** is a normal website plus a few small files that tell the phone how to
behave when the site is "installed":

| Piece | What it does |
|-------|--------------|
| `manifest.json` | name, short name under the icon, icons, colours, "open full screen" |
| Apple meta tags in `index.html` | the same for iOS (title, icon, status bar style) |
| Icons (PNG) | iOS needs a 180 px opaque picture; it rounds the corners itself |
| Service worker (`sw.js`) | a small script the browser runs in the background, between the app and the network |

Nothing is installed from a store: Safari's **Share > Add to Home Screen** does it.

## The flow, in order

| Step | Command | What came out |
|------|---------|---------------|
| Branch | `/speckit-specify` → git hook | `feature/003-installable-app`, made from `main` after 002 was merged |
| Spec | `/speckit-specify` | 4 user stories, FR-001..FR-014, no open questions |
| Clarify | skipped | the spec had no questions that would change the scope |
| Plan | `/speckit-plan` | research R1-R5, contract `contracts/pwa.md`, quickstart |
| Tasks | `/speckit-tasks` | 18 tasks, icons first so the look can be checked early |
| Analyze | skipped (manual coverage check) | every FR has at least one task |
| Implement | `/speckit-implement` | all tasks except the owner's validation on the iPhone |

## Lessons

- **Scope can be cut on purpose.** The owner wanted daily reminders too. The feature was cut to
  "installable app only" - the reminders get their own feature later. On iPhone, web push works
  only for apps added to the home screen, so this feature is also the foundation for them.
- **Know what you do *not* want cached.** A classic PWA caches the whole app to work offline.
  This app cannot work offline (it needs Gemini), so caching would only show old versions. The
  service worker here caches just a "No internet connection" page. The decision and the rejected
  options are in research R3.
- **Full screen removes the reload button.** In a home-screen app there is no address bar, so a
  blank error page would be a dead end. That is why the offline page has a **Try again** button.
- **Some rules need documented exceptions.** "All colours in `theme.css`" cannot hold for the
  manifest, which cannot read CSS variables. The copies are listed in a comment in `theme.css`.
- **Test the real path, again.** The built-in browser refused to register the service worker,
  and DevTools' "offline" switch did not affect the worker's own requests. The real check was:
  start a test server, let the worker install, **stop the server**, reload - the offline page
  appeared; start the server, press Try again - the app came back.
- **Some checks need the real device.** Service workers need HTTPS (except on localhost), and
  "Add to Home Screen" exists only on the phone, so the iPhone checks happen after the merge, on
  Render.

## Files

- Spec and design: `specs/003-installable-app/`
- Install guide for the owner: `docs/install-on-iphone.md`

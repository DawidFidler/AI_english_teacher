# Research: Installable App

Decisions for [plan.md](./plan.md). Format: Decision / Rationale / Alternatives considered.

## R1 - Icons

**Decision**: cut one square from Fidgy's base picture (`frontend/img/fidgy/base.jpg`, head and
shoulders, x 192-832, y 70-710 of 1024) and save it as opaque PNGs: 180 px
(`apple-touch-icon`), 192 px and 512 px (manifest), plus a 512 px "maskable" version with the face
scaled to 80 % on the app background colour, so Android/desktop masks do not cut the hair. The
images are made once with a PowerShell + System.Drawing script (as in feature 002) and committed.

**Rationale**: iOS uses `apple-touch-icon` (180 px) and rounds the corners itself; an opaque image
avoids black corners (FR-002). Reusing the existing picture needs no new artwork. When Fidgy's look
changes later, the script is run again.

**Alternatives considered**: SVG icon (iOS does not accept SVG touch icons); a drawn logo instead
of the face (less personal; the owner chose Fidgy as the app's character).

## R2 - Full screen and status bar on iOS

**Decision**: manifest `"display": "standalone"`, `"start_url": "/"`, `"scope": "/"`; in
`index.html` the meta tags `apple-mobile-web-app-capable` (kept) and `mobile-web-app-capable`,
`apple-mobile-web-app-title` = "Fidgy", `apple-mobile-web-app-status-bar-style` = `default`, and
`theme-color` = `#EEEDFE`. The existing `viewport-fit=cover` and the `env(safe-area-inset-*)`
paddings in `styles.css` stay.

**Rationale**: `standalone` removes Safari's bars (FR-004). With `default`, iOS shows dark status
bar text on a light bar, which is readable on the light violet background; `black-translucent`
would put white text on light violet (poor contrast). `start_url` "/" always opens the passcode
screen (FR-006). The safe-area paddings already keep content away from the notch and home bar
(FR-005).

**Alternatives considered**: `black-translucent` (content under the status bar, but white text on
a light background); `fullscreen` display (hides the clock and battery - not needed, and iOS
treats it as standalone anyway).

## R3 - Service worker and updates

**Decision**: a small service worker at `/sw.js`:

- on install: put `offline.html`, `theme.css` and `img/icons/icon-192.png` into a cache named
  `CACHE_NAME`, then activate at once (`skipWaiting`, `clients.claim`); on activate, delete
  caches with other names;
- on fetch: only page navigations are handled - try the network; if the network fails, answer
  with the cached `offline.html`. The three offline files are answered from the cache only if
  the network fails. Every other request (app code, images, `/api/*`) is not touched at all;
- the app registers it from `app.js` after load, only where `serviceWorker` exists.

`offline.html` is a self-contained page that links `theme.css`, shows the icon, the text "No
internet connection" and a "Try again" button that reloads the app.

**Rationale**: the app cannot work offline (it needs Gemini), so caching the app would only risk
showing an old version (FR-010, FR-011). Network-first for navigations plus the server's existing
`Cache-Control: no-cache` means a fresh start always loads the newest files. Without any service
worker, iOS would show a blank page or an error offline, with no way to reload in full screen
(no address bar) - hence the offline page (FR-009). `/sw.js` itself is served with `no-cache`,
so the browser notices a new service worker version on the next start.

**Alternatives considered**: cache-first "app shell" (classic PWA - fast and offline, but shows
stale versions and needs version bumps for every change; rejected by FR-011); no service worker
(simplest, but a blank screen offline with no reload option in full screen); a library such as
Workbox (adds a dependency for 40 lines of code - principle I).

## R4 - Colours outside `theme.css`

**Decision**: the manifest (`theme_color`, `background_color`), the `theme-color` meta tag and
the icon background repeat `--color-bg` (`#EEEDFE`). Each place has a note pointing to
`theme.css`; `theme.css` gets a comment listing these copies.

**Rationale**: the manifest and meta tags cannot read CSS variables. Feature 002's rule "colours
in one place" (FR-019 of 002) is kept as close as possible: one value, copied in documented
places.

**Alternatives considered**: generating the manifest from `theme.css` in the backend (code for a
value that changes rarely - principle I).

## R5 - Native app instead of a PWA

**Decision**: PWA only.

**Rationale**: a native iOS app needs a Mac with Xcode and an Apple Developer account (99 USD per
year), breaking principle II, and gives one user nothing a PWA cannot. Web push notifications,
planned for a later feature, work on iOS 16.4+ only for web apps added to the home screen - so
this feature is also the first step for the reminders.

**Alternatives considered**: native app (cost, Mac needed); a wrapper such as Capacitor (still
needs the App Store or developer signing); staying with the browser link (the status quo the
owner wants to leave).

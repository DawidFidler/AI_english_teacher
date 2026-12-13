# Data Model: Installable App

No database and no new backend data. Two small pieces of data describe the installed app.

## AppIdentity

What the phone shows for the installed app. Source of truth: `frontend/manifest.json`, mirrored in
`index.html` meta tags (contracts/pwa.md).

| Field | Value | Rule |
|-------|-------|------|
| `name` | "AI English Teacher" | full name (FR-003) |
| `short_name` | "Fidgy" | shown under the icon; same as `apple-mobile-web-app-title` (FR-003) |
| `start_url` | "/" | always opens the passcode screen (FR-006) |
| `scope` | "/" | the whole site belongs to the app |
| `display` | "standalone" | full screen, no browser bars (FR-004) |
| `theme_color` | "#EEEDFE" | equals `--color-bg` in `theme.css` (research R4) |
| `background_color` | "#EEEDFE" | shown while loading (FR-008) |
| `icons` | 192, 512, 512 maskable PNG | opaque, Fidgy's face (FR-002) |
| Apple touch icon | 180 px PNG | used by iOS for the home screen (FR-002) |

## OfflineCache

The only data stored on the phone (FR-011).

| Field | Value | Rule |
|-------|-------|------|
| `CACHE_NAME` | "fidgy-offline-v1" | bump the number when any cached file changes |
| entries | `/offline.html`, `/theme.css`, `/img/icons/icon-192.png` | nothing else; never `/api/*`, never app code |

Lifecycle: created when the service worker installs; replaced when a service worker with a new
`CACHE_NAME` activates (old caches deleted); removed when the owner removes the app from the home
screen.

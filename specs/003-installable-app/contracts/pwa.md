# Contract: Installable App (PWA files)

The URLs, headers and fields that the phone, the browser and the code rely on.

## Static files served at the site root

All are files in `frontend/`, served by the existing static file server (`FrontendFiles`), which
adds `Cache-Control: no-cache` to every response.

| URL | Content type (starts with) | Purpose |
|-----|---------------------------|---------|
| `/manifest.json` | `application/json` | web app manifest (AppIdentity, data-model.md) |
| `/sw.js` | `text/javascript` or `application/javascript` | service worker; must be at the root to control scope `/` |
| `/offline.html` | `text/html` | no-connection page (FR-009) |
| `/img/icons/icon-180.png` | `image/png` | Apple touch icon |
| `/img/icons/icon-192.png` | `image/png` | manifest icon, offline page picture |
| `/img/icons/icon-512.png` | `image/png` | manifest icon |
| `/img/icons/icon-maskable-512.png` | `image/png` | manifest icon, `purpose: maskable` |

## Manifest fields

Required in `/manifest.json`: `name`, `short_name`, `start_url` = "/", `scope` = "/", `display` =
"standalone", `theme_color`, `background_color`, and `icons` containing 192 px and 512 px PNGs
(one with `"purpose": "maskable"`). Values: data-model.md AppIdentity.

## Tags in `index.html` `<head>`

```html
<link rel="manifest" href="/manifest.json">
<link rel="apple-touch-icon" href="/img/icons/icon-180.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Fidgy">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="theme-color" content="#EEEDFE">
```

## Service worker behaviour (`/sw.js`)

| Request | Online | Offline |
|---------|--------|---------|
| Page navigation (any URL in scope) | network answer | cached `/offline.html` |
| `/offline.html`, `/theme.css`, `/img/icons/icon-192.png` | network answer | cached copy |
| Everything else (`/api/*`, JS, CSS, images) | not handled by the service worker | not handled (normal browser error) |

Registration: `app.js` calls `navigator.serviceWorker.register("/sw.js")` after the page loads,
only if `"serviceWorker" in navigator`; a failure is logged to the console and never blocks the
app.

## Offline page (`/offline.html`)

- Uses only `--color-*` variables from `theme.css` (linked, cached).
- Shows the icon, the heading "No internet connection", one sentence of help, and a
  `button#retry` labelled "Try again" that loads `/`.

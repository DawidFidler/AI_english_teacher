# Data Model: Partner Look and Feel

Everything lives in the browser's memory or in fixed configuration; nothing is stored.

## PartnerCharacter (fixed configuration)

| Field | Type | Rules |
|-------|------|-------|
| `name` | string | `"Fidgy"`; used in the partner prompt, under the avatar and as the transcript label (FR-006, FR-007, FR-015) |
| `voice` | string | prebuilt male voice, `config.LIVE_VOICE` = `"Orus"` (FR-008, research R1) |
| `look` | image frames + layer template | frames in `frontend/img/fidgy/`; layer positions in `#fidgy-template` (FR-005, research R5) |

## PartnerState (avatar state machine, `avatar.js`)

| Field | Type | Rules |
|-------|------|-------|
| `state` | `"waiting"` \| `"idle"` \| `"listening"` \| `"thinking"` \| `"speaking"` | exactly one at a time; written to `data-state` on the avatar root |
| `mouthOpen` | number 0-1 | from smoothed output loudness; 0 unless `state` is `speaking`; shown as mouth frame closed / half / open (FR-003, FR-004) |
| `greeting` | bool | true on the start screen: the wave animation plays (FR-016) |
| `lastUserVoiceAt` | timestamp | last moment the microphone level was above `LISTEN_LEVEL` |
| `thinkingSince` | timestamp or null | start of the thinking state, for the timeout |

State transitions (research R3):

```text
           connect ok
 waiting ─────────────► idle
                         │ ▲
       user voice /      │ │ no voice for ~700 ms and no turn end,
       "Speak" tapped    ▼ │ or thinking timeout (4 s)
                     listening
                         │
     turn ended (transcription arrived / "Done")
                         ▼
                      thinking ── partner audio starts ──► speaking
                                                            │
 any state ── partner audio starts ─────────────────────────┘
 speaking ── audio queue empty ──► idle (mouth closes within 0.5 s)
 session ends ──► avatar removed from the session view
```

Rules:
- `speaking` has priority: if partner audio plays, the state is `speaking` whatever else happens.
- When the user interrupts (`interrupted` from Live), playback is cleared, so `speaking` ends and
  the mouth closes (FR-003).

## TimeIndicator

| Field | Type | Rules |
|-------|------|-------|
| `remainingShare` | number 0-1 | `1 - elapsed / session_seconds`, clamped; drives the bar width (FR-009) |
| `wrappingUp` | bool | true from `wrap_up_at_seconds`; the bar changes colour (FR-010) |

Source values (`session_seconds`, `wrap_up_at_seconds`) come from `/api/unlock` as in feature 001
(FR-011). No numbers are displayed.

## Theme (fixed configuration, `theme.css`)

| Field | Type | Rules |
|-------|------|-------|
| `--color-*` | CSS colours | palette in research R4; every text/background pair ≥ 4.5:1 (FR-018) |

All other CSS uses only these variables for colours (FR-019).

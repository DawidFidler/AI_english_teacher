# Data Model: Daily Voice Conversation Practice (MVP)

**Feature**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

Nothing is persisted (FR-015). Browser-side entities live in JavaScript memory for one page
visit; server-side entities live in process memory.

## Browser side

### ConversationSession

| Field | Type | Rules |
|-------|------|-------|
| `startedAt` | timestamp | set when the Live connection opens |
| `endedAt` | timestamp or null | set when the session closes |
| `endReason` | `"time_limit"` \| `"user_ended"` \| `"error"` | required once ended |
| `talkMode` | `"auto"` \| `"button"` | chosen on the start screen, default `"auto"` (FR-018) |
| `userSpeaking` | bool | button mode only: true between "Speak" and "Done" (FR-020) |
| `turns` | list of TranscriptTurn | ordered by time |
| `userAudio` | 16 kHz mono PCM chunks | only the user's microphone audio |

State transitions:

```
idle --tap Start--> connecting --connected--> active --(4:40)--> wrapping_up --goodbye done / 5:30--> ended
                        |                       |--tap End-------------------------------------> ended
                        |--error--> ended       |--error (connection lost, limit reached)------> ended
ended --> feedback_loading --> feedback_shown --tap "New conversation"--> idle
```

### TranscriptTurn

| Field | Type | Rules |
|-------|------|-------|
| `speaker` | `"user"` \| `"partner"` | required |
| `text` | string | required, may be empty only if transcription failed |

Built from Live API `input_audio_transcription` (user) and `output_audio_transcription`
(partner) fragments, merged per turn.

## Server side

### AccessGuard (in memory)

| Field | Type | Rules |
|-------|------|-------|
| `failed_attempts` | int | reset to 0 on a correct passcode |
| `locked_until` | timestamp or null | set to now + `LOCKOUT_SECONDS` when `failed_attempts` reaches `MAX_ATTEMPTS` |
| `access_tokens` | map token → expiry | random 32-byte URL-safe tokens, valid `ACCESS_TOKEN_TTL_SECONDS` |

Rules:
- While `now < locked_until`, every unlock attempt is refused (even a correct one).
- When the lock expires, `failed_attempts` resets to 0.
- Expired access tokens are rejected and removed.

## Shared (API payloads)

### FeedbackReport

| Field | Type | Rules |
|-------|------|-------|
| `mistakes` | list of Mistake | may be empty |
| `pronunciation` | list of PronunciationNote | may be empty |
| `tips` | list of Tip | 2-3 items when `enough_speech` is true, otherwise empty |
| `enough_speech` | bool | false when the user's turns contain fewer than `MIN_USER_WORDS` (15) words in total |

### Mistake

| Field | Type | Rules |
|-------|------|-------|
| `original` | string | what the user said |
| `corrected` | string | corrected version |
| `explanation_en` | string | short, B1-level English |
| `explanation_pl` | string | short Polish translation (FR-012) |

### PronunciationNote

| Field | Type | Rules |
|-------|------|-------|
| `phrase` | string | word or phrase |
| `note_en` | string | short description |
| `note_pl` | string | Polish translation |

### Tip

| Field | Type | Rules |
|-------|------|-------|
| `text_en` | string | short tip |
| `text_pl` | string | Polish translation |

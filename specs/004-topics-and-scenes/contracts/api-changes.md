# API Changes: Topics and Scenes

Base contract: [specs/001-voice-conversation-practice/contracts/api.md](../../001-voice-conversation-practice/contracts/api.md).
Only the differences are listed here.

## `POST /api/unlock` - response 200 gets `topics`

```json
{
  "access_token": "...",
  "expires_in": 3600,
  "session_seconds": 300,
  "wrap_up_at_seconds": 280,
  "hard_stop_seconds": 330,
  "default_topic_id": "free_chat",
  "session_lengths": [
    {"seconds": 180, "wrap_up_at_seconds": 160, "hard_stop_seconds": 210},
    {"seconds": 300, "wrap_up_at_seconds": 280, "hard_stop_seconds": 330},
    {"seconds": 600, "wrap_up_at_seconds": 580, "hard_stop_seconds": 630}
  ],
  "topics": [
    {"id": "free_chat", "name": "Free chat", "group": "talk", "icon": "💬", "hint": ""},
    {"id": "surprise", "name": "Surprise me", "group": "talk", "icon": "🎲", "hint": ""},
    {"id": "travel", "name": "Travel", "group": "topic", "icon": "✈️", "hint": ""},
    {"id": "restaurant", "name": "At a restaurant", "group": "scene", "icon": "🍽️", "hint": "You are a guest, Fidgy is the waiter."}
  ]
}
```

(`topics` lists all entries in display order; the example is shortened. The existing
`session_seconds`, `wrap_up_at_seconds` and `hard_stop_seconds` stay and describe the default
length, 300 s.)

## `POST /api/live-token` - request gets `topic_id`, response gets `topic`

Request:

```json
{ "talk_mode": "auto", "topic_id": "travel", "session_seconds": 180 }
```

- `session_seconds`: optional, default `300`; must be one of the `session_lengths`, otherwise
  **422** `{"error": "unknown_length", "message": "This session length is not available."}` and no
  Live token is created.

- `topic_id`: optional, default `"free_chat"`; must be one of the catalogue ids, otherwise
  **422** `{"error": "unknown_topic", "message": "This topic is not available. Please choose another one."}`
  and no Live token is created.

Response `200` gets three fields:

```json
{
  "topic": {"id": "travel", "name": "Travel", "group": "topic", "icon": "✈️"},
  "session_seconds": 180,
  "nudge_message": "The learner has been quiet for a while. Continue the conversation now ..."
}
```

For `"surprise"` the `topic` is the entry the server picked; for `"free_chat"` it is
`{"id": "free_chat", "name": "Free chat", "group": "talk", "icon": "💬"}`.

The system instruction locked into the token = base rules + the section for the resolved choice
(research R2) + one sentence with the session length (research R6).

`nudge_message` is sent by the browser into the Live session after about 10 seconds of silence
(research R7), the same way as `wrap_up_message`.

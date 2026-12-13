# Data Model: Topics and Scenes

All data is fixed in `backend/app/topics.py`; nothing is stored on the server.

## Topic

| Field | Type | Rule |
|-------|------|------|
| `id` | str | unique snake_case, e.g. `travel` |
| `name` | str | shown to the user, e.g. "Travel" |
| `guidance` | str | server only: what sides of the topic Fidgy explores |

The 8 topics: `travel`, `food`, `films`, `work`, `sport`, `music`, `childhood`, `future_plans`
(FR-002).

## Scene

| Field | Type | Rule |
|-------|------|------|
| `id` | str | unique snake_case, e.g. `restaurant` |
| `name` | str | shown to the user, e.g. "At a restaurant" |
| `fidgy_role` | str | e.g. "the waiter" |
| `learner_role` | str | e.g. "a guest" - also shown as a hint on the start screen |
| `setting` | str | server only: one sentence on the situation and its goal |
| `steps` | tuple of str | server only: 5-6 ordered parts of the scene (FR-019) |

The 8 scenes: `restaurant`, `doctor`, `job_interview`, `airport`, `hotel`, `clothes_shop`,
`asking_the_way`, `party_planning` (FR-003).

## FreeChatAngle

A plain string, server only, e.g. "a small everyday object the learner could not live without".
About 12 of them; one is chosen at random for every free chat (FR-006).

## ConversationChoice

What the browser sends as `topic_id`.

| Value | Meaning | Resolved on the server to |
|-------|---------|---------------------------|
| `free_chat` (default) | Free chat | a random FreeChatAngle |
| `surprise` | Surprise me | a random Topic or Scene (FR-007) |
| a Topic `id` | that topic | the Topic |
| a Scene `id` | that scene | the Scene |
| anything else | - | rejected with 422, no token created (FR-010) |

All ids are unique across topics, scenes and the two special choices.

## Catalogue entry sent to the browser

`{"id": "...", "name": "...", "group": "talk" | "topic" | "scene", "icon": "...", "hint": "..."}` -
`icon` is one emoji (FR-016); `hint` is only for scenes ("You are a guest, Fidgy is the waiter.");
no guidance text is sent.

## Remembered choice (browser)

`localStorage["fidgy.topic"]` = the last chosen id. Ignored if not in the catalogue (spec edge case).

## SessionLength (added 2026-12-13, User Story 5)

| Field | Type | Rule |
|-------|------|------|
| `seconds` | int | one of `config.SESSION_LENGTHS_SECONDS` = 180, 300, 600 |
| `wrap_up_at_seconds` | int | `seconds - WRAP_UP_LEAD_SECONDS` (20) |
| `hard_stop_seconds` | int | `seconds + HARD_STOP_GRACE_SECONDS` (30) |

Default: 300 s, selected every time the start screen opens; not stored anywhere (FR-013).

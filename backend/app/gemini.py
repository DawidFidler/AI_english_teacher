"""Calls to the Gemini API. The API key is used only here, on the server (Constitution IV)."""

import datetime
from collections.abc import Callable

from google import genai
from google.genai import types
from pydantic import BaseModel, ValidationError

from app import config, prompts


class GeminiUnavailableError(RuntimeError):
    """Gemini refused or failed (e.g. free-tier limit reached)."""


# --- Feedback report (data-model.md FeedbackReport, Mistake, PronunciationNote, Tip) ---


class Mistake(BaseModel):
    original: str
    corrected: str
    explanation_en: str
    explanation_pl: str


class PronunciationNote(BaseModel):
    phrase: str
    note_en: str
    note_pl: str


class Tip(BaseModel):
    text_en: str
    text_pl: str


class ModelFeedback(BaseModel):
    """What the feedback model must return (its JSON response schema)."""

    mistakes: list[Mistake]
    pronunciation: list[PronunciationNote]
    tips: list[Tip]


class FeedbackReport(ModelFeedback):
    enough_speech: bool


def not_enough_speech_report() -> dict:
    return FeedbackReport(enough_speech=False, mistakes=[], pronunciation=[], tips=[]).model_dump()


def _realtime_input_config(talk_mode: str) -> dict:
    """Turn-taking settings (research R12)."""
    if talk_mode == "button":
        # The browser marks the user's turn itself with activityStart / activityEnd.
        return {"automatic_activity_detection": {"disabled": True}}
    # auto: wait for a longer silence before treating the user's turn as finished.
    return {
        "automatic_activity_detection": {
            "end_of_speech_sensitivity": "END_SENSITIVITY_LOW",
            "silence_duration_ms": config.AUTO_SILENCE_MS,
        }
    }


def _live_connect_config(talk_mode: str, system_instruction: str) -> dict:
    """Session settings locked into the ephemeral token (research R2)."""
    live_config: dict = {
        "response_modalities": ["AUDIO"],
        "system_instruction": system_instruction,
        "input_audio_transcription": {},
        "output_audio_transcription": {},
        "realtime_input_config": _realtime_input_config(talk_mode),
    }
    if config.LIVE_VOICE:
        live_config["speech_config"] = {
            "voice_config": {"prebuilt_voice_config": {"voice_name": config.LIVE_VOICE}}
        }
    return live_config


def create_live_token(api_key: str, talk_mode: str, system_instruction: str) -> dict:
    """Create a one-use ephemeral token for one Gemini Live session.

    `system_instruction` is Fidgy's full instruction for this session (base rules + the chosen
    topic, built by app.topics - feature 004).

    Returns the fields of the /api/live-token response (contracts/api.md).
    """
    now = datetime.datetime.now(tz=datetime.timezone.utc)
    expire_time = now + datetime.timedelta(seconds=config.LIVE_TOKEN_EXPIRE_SECONDS)
    client = genai.Client(api_key=api_key, http_options={"api_version": config.LIVE_API_VERSION})
    try:
        token = client.auth_tokens.create(
            config={
                "uses": 1,
                "expire_time": expire_time,
                "new_session_expire_time": now
                + datetime.timedelta(seconds=config.LIVE_TOKEN_SESSION_START_SECONDS),
                "live_connect_constraints": {
                    "model": config.LIVE_MODEL,
                    "config": _live_connect_config(talk_mode, system_instruction),
                },
            }
        )
    except Exception as exc:  # any SDK/network error means "service unavailable" for the user
        raise GeminiUnavailableError(str(exc)) from exc

    return {
        "token": token.name,
        "model": config.LIVE_MODEL,
        "api_version": config.LIVE_API_VERSION,
        "talk_mode": talk_mode,
        "expires_at": expire_time.isoformat().replace("+00:00", "Z"),
        "kickoff_message": prompts.KICKOFF_MESSAGE,
        "wrap_up_message": prompts.WRAP_UP_MESSAGE,
        "nudge_message": prompts.NUDGE_MESSAGE,  # after silence (feature 004, FR-020)
    }


def analyse_feedback(
    turns: list[dict], audio_wav: bytes | None, generate: Callable[[list], str]
) -> dict:
    """Ask the feedback model for a report; retry once on invalid JSON (research R6).

    `generate(contents)` makes the actual model call and returns the response text, so tests
    can replace it.
    """
    contents: list = []
    if audio_wav:
        contents.append(types.Part.from_bytes(data=audio_wav, mime_type="audio/wav"))
    contents.append(prompts.feedback_prompt(turns, has_audio=bool(audio_wav)))

    for _attempt in range(2):
        try:
            text = generate(contents)
        except Exception as exc:  # any SDK/network error means "service unavailable"
            raise GeminiUnavailableError(str(exc)) from exc
        try:
            parsed = ModelFeedback.model_validate_json(text or "")
        except ValidationError:
            continue  # invalid JSON - try once more
        parsed.tips = parsed.tips[:3]
        return FeedbackReport(enough_speech=True, **parsed.model_dump()).model_dump()
    raise GeminiUnavailableError("The feedback model returned invalid JSON twice.")


def feedback_generator(api_key: str) -> Callable[[list], str]:
    """The real model call used by analyse_feedback()."""
    client = genai.Client(api_key=api_key)
    generation_config = types.GenerateContentConfig(
        system_instruction=prompts.FEEDBACK_SYSTEM_INSTRUCTION,
        response_mime_type="application/json",
        response_schema=ModelFeedback,
        temperature=0.2,
    )

    def generate(contents: list) -> str:
        response = client.models.generate_content(
            model=config.FEEDBACK_MODEL, contents=contents, config=generation_config
        )
        return response.text

    return generate

"""Calls to the Gemini API. The API key is used only here, on the server (Constitution IV)."""

import datetime

from google import genai

from app import config, prompts


class GeminiUnavailableError(RuntimeError):
    """Gemini refused or failed (e.g. free-tier limit reached)."""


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


def _live_connect_config(talk_mode: str) -> dict:
    """Session settings locked into the ephemeral token (research R2)."""
    live_config: dict = {
        "response_modalities": ["AUDIO"],
        "system_instruction": prompts.PARTNER_SYSTEM_INSTRUCTION,
        "input_audio_transcription": {},
        "output_audio_transcription": {},
        "realtime_input_config": _realtime_input_config(talk_mode),
    }
    if config.LIVE_VOICE:
        live_config["speech_config"] = {
            "voice_config": {"prebuilt_voice_config": {"voice_name": config.LIVE_VOICE}}
        }
    return live_config


def create_live_token(api_key: str, talk_mode: str) -> dict:
    """Create a one-use ephemeral token for one Gemini Live session.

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
                    "config": _live_connect_config(talk_mode),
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
    }

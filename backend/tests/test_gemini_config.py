"""The settings locked into the Live token: turn-taking (research R12), voice and name (feature 002)."""

from google.genai import types

from app import config, prompts

INSTRUCTION = "You are Fidgy. Test instruction."
from app.gemini import _live_connect_config


def test_auto_mode_waits_for_longer_silence():
    detection = _live_connect_config("auto", INSTRUCTION)["realtime_input_config"]["automatic_activity_detection"]

    assert detection["end_of_speech_sensitivity"] == "END_SENSITIVITY_LOW"
    assert detection["silence_duration_ms"] == config.AUTO_SILENCE_MS


def test_button_mode_disables_automatic_detection():
    detection = _live_connect_config("button", INSTRUCTION)["realtime_input_config"]["automatic_activity_detection"]

    assert detection == {"disabled": True}


def test_configs_are_valid_for_the_sdk():
    for mode in config.TALK_MODES:
        parsed = types.LiveConnectConfig(**_live_connect_config(mode, INSTRUCTION))
        assert parsed.realtime_input_config is not None


def test_male_voice_is_locked_for_both_talk_modes():
    # Feature 002 FR-008: the same male voice in every session.
    for mode in config.TALK_MODES:
        parsed = types.LiveConnectConfig(**_live_connect_config(mode, INSTRUCTION))
        assert parsed.speech_config.voice_config.prebuilt_voice_config.voice_name == config.LIVE_VOICE
    assert config.LIVE_VOICE


def test_partner_is_called_fidgy():
    # Feature 002 FR-006: he introduces himself as Fidgy and tells his name when asked.
    assert "You are Fidgy" in prompts.PARTNER_SYSTEM_INSTRUCTION
    assert "I'm Fidgy" in prompts.PARTNER_SYSTEM_INSTRUCTION
    assert "Alex" not in prompts.PARTNER_SYSTEM_INSTRUCTION


def test_session_instruction_is_locked_into_the_token():
    # Feature 004 FR-010: the instruction built on the server (with the topic) goes into the token.
    parsed = types.LiveConnectConfig(**_live_connect_config("auto", INSTRUCTION))
    assert "Test instruction." in str(parsed.system_instruction)


def test_live_token_response_carries_the_nudge_message(monkeypatch):
    # Feature 004 FR-020: the silence nudge text comes from the server, like the wrap-up text.
    from app import gemini

    class FakeTokens:
        def create(self, config):
            return types.AuthToken(name="auth_tokens/fake")

    class FakeClient:
        def __init__(self, **_):
            self.auth_tokens = FakeTokens()

    monkeypatch.setattr(gemini.genai, "Client", FakeClient)
    result = gemini.create_live_token("key", "auto", INSTRUCTION)
    assert result["nudge_message"] == prompts.NUDGE_MESSAGE
    assert result["wrap_up_message"] == prompts.WRAP_UP_MESSAGE

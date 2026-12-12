"""The settings locked into the Live token: turn-taking (research R12), voice and name (feature 002)."""

from google.genai import types

from app import config, prompts
from app.gemini import _live_connect_config


def test_auto_mode_waits_for_longer_silence():
    detection = _live_connect_config("auto")["realtime_input_config"]["automatic_activity_detection"]

    assert detection["end_of_speech_sensitivity"] == "END_SENSITIVITY_LOW"
    assert detection["silence_duration_ms"] == config.AUTO_SILENCE_MS


def test_button_mode_disables_automatic_detection():
    detection = _live_connect_config("button")["realtime_input_config"]["automatic_activity_detection"]

    assert detection == {"disabled": True}


def test_configs_are_valid_for_the_sdk():
    for mode in config.TALK_MODES:
        parsed = types.LiveConnectConfig(**_live_connect_config(mode))
        assert parsed.realtime_input_config is not None


def test_male_voice_is_locked_for_both_talk_modes():
    # Feature 002 FR-008: the same male voice in every session.
    for mode in config.TALK_MODES:
        parsed = types.LiveConnectConfig(**_live_connect_config(mode))
        assert parsed.speech_config.voice_config.prebuilt_voice_config.voice_name == config.LIVE_VOICE
    assert config.LIVE_VOICE


def test_partner_is_called_fidgy():
    # Feature 002 FR-006: he introduces himself as Fidgy and tells his name when asked.
    assert "You are Fidgy" in prompts.PARTNER_SYSTEM_INSTRUCTION
    assert "I'm Fidgy" in prompts.PARTNER_SYSTEM_INSTRUCTION
    assert "Alex" not in prompts.PARTNER_SYSTEM_INSTRUCTION

"""The turn-taking settings locked into the Live token (research R12)."""

from google.genai import types

from app import config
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

"""POST /api/feedback (User Story 2, contracts/api.md) with a faked feedback model."""

import base64
import json

from fastapi.testclient import TestClient

from app import config

VALID_REPORT = {
    "mistakes": [
        {
            "original": "I go to cinema yesterday",
            "corrected": "I went to the cinema yesterday",
            "explanation_en": "Use past simple for finished actions.",
            "explanation_pl": "Używaj czasu przeszłego dla zakończonych czynności.",
        }
    ],
    "pronunciation": [{"phrase": "comfortable", "note_en": "Say KUMF-ta-bul.", "note_pl": "Mów KAMF-ta-bul."}],
    "tips": [
        {"text_en": "Use past tenses.", "text_pl": "Używaj czasów przeszłych."},
        {"text_en": "Add details.", "text_pl": "Dodawaj szczegóły."},
    ],
}


def user_turns(word_count: int) -> list[dict]:
    return [
        {"speaker": "partner", "text": "Hi! How was your day?"},
        {"speaker": "user", "text": " ".join(["word"] * word_count)},
    ]


def test_valid_report_is_returned(client: TestClient, auth_header: dict, feedback_model):
    feedback_model.responses = [json.dumps(VALID_REPORT)]

    response = client.post(
        "/api/feedback", headers=auth_header, json={"turns": user_turns(config.MIN_USER_WORDS)}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["enough_speech"] is True
    assert body["mistakes"][0]["corrected"] == "I went to the cinema yesterday"
    assert len(body["tips"]) == 2


def test_audio_is_sent_to_the_model(client: TestClient, auth_header: dict, feedback_model):
    feedback_model.responses = [json.dumps(VALID_REPORT)]
    wav = b"RIFF" + b"\x00" * 100

    client.post(
        "/api/feedback",
        headers=auth_header,
        json={"turns": user_turns(20), "audio_wav_base64": base64.b64encode(wav).decode()},
    )

    audio_part = feedback_model.calls[0][0]
    assert audio_part.inline_data.data == wav
    assert audio_part.inline_data.mime_type == "audio/wav"


def test_invalid_json_is_retried_once(client: TestClient, auth_header: dict, feedback_model):
    feedback_model.responses = ["not json", json.dumps(VALID_REPORT)]

    response = client.post("/api/feedback", headers=auth_header, json={"turns": user_turns(20)})

    assert response.status_code == 200
    assert len(feedback_model.calls) == 2


def test_invalid_json_twice_returns_503(client: TestClient, auth_header: dict, feedback_model):
    feedback_model.responses = ["not json", '{"mistakes": "wrong shape"}']

    response = client.post("/api/feedback", headers=auth_header, json={"turns": user_turns(20)})

    assert response.status_code == 503
    assert response.json()["error"] == "service_unavailable"


def test_model_failure_returns_503(client: TestClient, auth_header: dict, feedback_model):
    feedback_model.fail_with = RuntimeError("quota exceeded")

    response = client.post("/api/feedback", headers=auth_header, json={"turns": user_turns(20)})

    assert response.status_code == 503


def test_not_enough_speech_skips_the_model(client: TestClient, auth_header: dict, feedback_model):
    response = client.post(
        "/api/feedback", headers=auth_header, json={"turns": user_turns(config.MIN_USER_WORDS - 1)}
    )

    assert response.status_code == 200
    assert response.json() == {"enough_speech": False, "mistakes": [], "pronunciation": [], "tips": []}
    assert feedback_model.calls == []


def test_partner_words_do_not_count_as_speech(client: TestClient, auth_header: dict, feedback_model):
    turns = [{"speaker": "partner", "text": " ".join(["word"] * 50)}]

    response = client.post("/api/feedback", headers=auth_header, json={"turns": turns})

    assert response.json()["enough_speech"] is False


def test_too_large_audio_returns_413(client: TestClient, auth_header: dict, feedback_model):
    too_big = "A" * ((config.MAX_AUDIO_BYTES + 3) * 4 // 3 + 4)

    response = client.post(
        "/api/feedback", headers=auth_header, json={"turns": user_turns(20), "audio_wav_base64": too_big}
    )

    assert response.status_code == 413


def test_bad_speaker_returns_422(client: TestClient, auth_header: dict):
    turns = [{"speaker": "teacher", "text": "hello"}]

    response = client.post("/api/feedback", headers=auth_header, json={"turns": turns})

    assert response.status_code == 422


def test_invalid_base64_returns_422(client: TestClient, auth_header: dict):
    response = client.post(
        "/api/feedback", headers=auth_header, json={"turns": user_turns(20), "audio_wav_base64": "%%%"}
    )

    assert response.status_code == 422


def test_feedback_requires_access_token(client: TestClient, feedback_model):
    response = client.post("/api/feedback", json={"turns": user_turns(20)})

    assert response.status_code == 401
    assert feedback_model.calls == []

"""Topic and scene catalogue and Fidgy's instruction (feature 004, specs/004-topics-and-scenes)."""

import random

import pytest

from app import prompts, topics
from app.topics import FreeChat, Scene, Topic


def test_eight_topics_and_eight_scenes():
    # FR-002, FR-003
    assert len(topics.TOPICS) >= 8
    assert len(topics.SCENES) >= 8


def test_ids_are_unique_across_all_choices():
    ids = [entry["id"] for entry in topics.catalogue()]
    assert len(ids) == len(set(ids))
    assert ids[:2] == [topics.DEFAULT_TOPIC_ID, topics.SURPRISE_ID]


def test_catalogue_sends_no_guidance_to_the_browser():
    # FR-010: instructions stay on the server.
    for entry in topics.catalogue():
        assert set(entry) == {"id", "name", "group", "icon", "hint"}
        assert entry["icon"]
        assert entry["group"] in {"talk", "topic", "scene"}


def test_scenes_have_a_role_hint():
    hints = {e["id"]: e["hint"] for e in topics.catalogue() if e["group"] == "scene"}
    assert hints["restaurant"] == "You are a guest, Fidgy is the waiter."


def test_free_chat_resolves_to_a_random_angle():
    resolved, surprise = topics.resolve_choice("free_chat", random.Random(1))
    assert isinstance(resolved, FreeChat)
    assert resolved.angle in topics.FREE_CHAT_ANGLES
    assert surprise is False


def test_free_chat_angles_vary():
    # SC-004: different openings - the angle is chosen in code, not by the model.
    rng = random.Random(7)
    angles = {topics.resolve_choice("free_chat", rng)[0].angle for _ in range(5)}
    assert len(angles) >= 4


def test_surprise_picks_a_ready_topic_or_scene():
    rng = random.Random(3)
    for _ in range(20):
        resolved, surprise = topics.resolve_choice("surprise", rng)
        assert surprise is True
        assert resolved in (*topics.TOPICS, *topics.SCENES)


def test_topic_and_scene_ids_resolve_to_themselves():
    rng = random.Random(0)
    assert topics.resolve_choice("travel", rng)[0].name == "Travel"
    assert isinstance(topics.resolve_choice("doctor", rng)[0], Scene)


def test_unknown_id_is_not_known():
    assert not topics.is_known("pirates")
    with pytest.raises(KeyError):
        topics.resolve_choice("pirates", random.Random(0))


@pytest.mark.parametrize(
    "resolved",
    [FreeChat(angle="the weather"), topics.TOPICS[0], topics.SCENES[0]],
    ids=["free_chat", "topic", "scene"],
)
def test_every_instruction_keeps_the_base_rules(resolved):
    # FR-011: B1, no corrections, no Polish, wrap-up - for every choice.
    instruction = topics.build_partner_instruction(resolved)
    assert instruction.startswith(prompts.PARTNER_SYSTEM_INSTRUCTION)
    assert "Never correct mistakes" in instruction
    assert "Today's conversation" in instruction


def test_topic_instruction_names_the_topic():
    instruction = topics.build_partner_instruction(topics.resolve_choice("travel", random.Random(0))[0])
    assert "Today's conversation topic: Travel." in instruction


def test_scene_instruction_explains_both_roles_and_how_to_return():
    scene = topics.resolve_choice("restaurant", random.Random(0))[0]
    instruction = topics.build_partner_instruction(scene)
    assert "You play the waiter. The learner plays a guest." in instruction
    assert "go back to the scene" in instruction


def test_free_chat_instruction_uses_the_angle_and_avoids_the_usual_opening():
    instruction = topics.build_partner_instruction(FreeChat(angle="a hobby the learner has"))
    assert "a hobby the learner has" in instruction
    assert 'Do not start with "How was your day?"' in instruction


def test_surprise_instruction_asks_fidgy_to_announce_the_choice():
    instruction = topics.build_partner_instruction(topics.TOPICS[2], surprise=True)
    assert "tell them in one short sentence what you have chosen" in instruction


def test_public_topic_for_each_kind():
    assert topics.public_topic(FreeChat(angle="x")) == {
        "id": "free_chat", "name": "Free chat", "group": "talk", "icon": "💬"
    }
    assert topics.public_topic(topics.TOPICS[0])["group"] == "topic"
    assert isinstance(topics.TOPICS[0], Topic)
    assert topics.public_topic(topics.SCENES[0])["group"] == "scene"


def test_instruction_tells_fidgy_the_session_length():
    # Feature 004 FR-014 (User Story 5)
    instruction = topics.build_partner_instruction(topics.TOPICS[0], session_seconds=180)
    assert instruction.rstrip().endswith("This session lasts about 3 minutes.")
    assert "about 5 minutes" not in prompts.PARTNER_SYSTEM_INSTRUCTION


# --- Keeping the conversation going (FR-018 to FR-020, research R7) ---


def test_base_rules_make_fidgy_keep_asking():
    rules = prompts.PARTNER_SYSTEM_INSTRUCTION
    assert "EVERY turn of yours ends with a question" in rules
    assert "Never say goodbye, never end the scene" in rules


@pytest.mark.parametrize("scene", topics.SCENES, ids=[s.id for s in topics.SCENES])
def test_every_scene_has_steps_in_its_instruction(scene):
    assert 5 <= len(scene.steps) <= 6
    instruction = topics.build_partner_instruction(scene)
    for number, step in enumerate(scene.steps, start=1):
        assert f"{number}. {step}" in instruction
    assert "never finish the scene before the time is up" in instruction


def test_nudge_message_asks_for_a_new_question_without_goodbye():
    assert "new, simple question" in prompts.NUDGE_MESSAGE
    assert "Do not say goodbye" in prompts.NUDGE_MESSAGE

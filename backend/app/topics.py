"""Topics and role-play scenes for a conversation (feature 004, data-model.md).

The ONE place to add or change a topic. Only id, name, group and hint go to the browser; the
guidance for Fidgy stays on the server and is locked into the Live token (research R1, R2).
"""

import random
from dataclasses import dataclass

from app import prompts

DEFAULT_TOPIC_ID = "free_chat"
SURPRISE_ID = "surprise"
FREE_CHAT_ICON = "💬"
SURPRISE_ICON = "🎲"


@dataclass(frozen=True)
class Topic:
    id: str
    name: str
    icon: str  # one emoji, shown on the start screen (FR-016)
    guidance: str  # server only: what sides of the topic Fidgy explores


@dataclass(frozen=True)
class Scene:
    id: str
    name: str
    icon: str
    fidgy_role: str
    learner_role: str
    setting: str  # server only: the situation and its goal
    steps: tuple[str, ...]  # server only: ordered parts Fidgy works through (FR-019)


TOPICS: tuple[Topic, ...] = (
    Topic("travel", "Travel", "✈️",
          "trips the learner has taken, dream destinations, how they like to travel, packing, "
          "funny or difficult travel moments"),
    Topic("food", "Food and cooking", "🍝",
          "favourite dishes, cooking at home, Polish food, restaurants, food from other "
          "countries, a recipe they could explain"),
    Topic("films", "Films and series", "🎬",
          "what they are watching now, favourite films and actors, genres, cinema or streaming, "
          "a story they could recommend"),
    Topic("work", "Work and studies", "💼",
          "what they do, a typical working day, what they like and dislike about it, "
          "colleagues, skills they are learning, plans for their career"),
    Topic("sport", "Sport and health", "⚽",
          "sports they do or watch, staying active, healthy habits, sleep, a sports event "
          "they remember"),
    Topic("music", "Music", "🎵",
          "music they listen to, concerts, instruments, songs with memories, music for "
          "different moods"),
    Topic("childhood", "Childhood memories", "🧸",
          "games they played, school, holidays as a child, their family home, how things "
          "have changed since then"),
    Topic("future_plans", "Future plans", "🔮",
          "plans for the next weekend, the next holiday and the next years, goals, dreams, "
          "things they would like to learn"),
)

SCENES: tuple[Scene, ...] = (
    Scene("restaurant", "At a restaurant", "🍽️", "the waiter", "a guest",
          "A guest has dinner at a restaurant, from the welcome to paying the bill.",
          ("welcome the guest, ask how many people and where they would like to sit",
           "offer drinks and ask what they would like",
           "explain two or three dishes and ask what they want to order and why",
           "ask how they want it cooked and if they have any allergies",
           "bring the food with a small problem (a wrong side dish) and ask how to fix it",
           "offer a dessert and coffee, then bring the bill and ask how they want to pay")),
    Scene("doctor", "At the doctor's", "🩺", "the doctor", "a patient",
          "A patient visits a family doctor because they do not feel well.",
          ("ask what the problem is",
           "ask when it started and how it has changed",
           "ask about other symptoms, sleep and food",
           "ask about their work, sport and daily habits",
           "explain a simple treatment and ask if they have questions or worries",
           "ask about allergies and medicines they take, then plan the next visit")),
    Scene("job_interview", "Job interview", "🤝", "the interviewer", "a candidate",
          "A friendly job interview; the candidate chooses the job at the start.",
          ("ask which job they are applying for and why",
           "ask about their experience and a typical day in their last job",
           "ask about their strengths and one weakness",
           "ask them to describe a difficult situation at work and what they did",
           "ask where they see themselves in five years",
           "ask what questions they have about the company, then talk about the start date")),
    Scene("airport", "At the airport", "🛫", "the check-in assistant", "a passenger",
          "A passenger checks in for a flight and has a few problems on the way.",
          ("ask where they are flying and for their passport",
           "ask how many bags they have and what is inside",
           "say the bag is too heavy and ask what they want to do",
           "ask about a seat - window or aisle - and why",
           "tell them the flight is delayed by one hour and ask how they will spend the time",
           "explain the gate and boarding time and ask if they need anything else")),
    Scene("hotel", "At a hotel reception", "🏨", "the receptionist", "a guest",
          "A guest stays at a hotel for a few days, from check-in to check-out.",
          ("check the guest in: name, booking, how many nights, passport",
           "ask what kind of room they prefer (quiet, view, bed) and why",
           "explain breakfast and Wi-Fi and ask if they have plans for their stay",
           "recommend places nearby and ask what they like to do and eat",
           "the guest's room has a problem (noise, no hot water): ask them to describe it",
           "on the last day, ask about their stay and if they need a taxi or late check-out")),
    Scene("clothes_shop", "In a clothes shop", "👕", "the shop assistant", "a customer",
          "A customer buys clothes for a special occasion.",
          ("ask what they are looking for and for what occasion",
           "ask about size, colour and style they like",
           "offer two options and ask which they prefer and why",
           "after they try it on, say it is too small and ask what they want instead",
           "talk about the price, a discount and the payment",
           "ask if they want something to go with it (shoes, a bag) and explain returns")),
    Scene("asking_the_way", "Asking the way", "🗺️", "a local person in the street", "a tourist",
          "A tourist is lost in a city and asks a friendly local for help.",
          ("ask where they want to go and where they are from",
           "explain the way to a museum and ask them to repeat it back",
           "ask how long they are staying and what they want to see",
           "recommend a good place to eat and ask what food they like",
           "explain how to get to the train station by bus and ask about their ticket",
           "ask about their impressions of the city and their plans for the evening")),
    Scene("party_planning", "Planning a party", "🎉", "a friend", "a friend",
          "Two friends plan a birthday party for another friend.",
          ("ask whose birthday it is and what kind of party they imagine",
           "agree on the date, the time and the place",
           "make a guest list and ask who should come and why",
           "plan the food and drinks",
           "plan the music, games or decorations",
           "decide who does what and ask about a present")),
)

FREE_CHAT_ANGLES: tuple[str, ...] = (
    "the learner's day today",
    "something that made the learner smile this week",
    "a small everyday object the learner could not live without",
    "the weather and how it changes the learner's plans",
    "a place in the learner's town or city that they like",
    "what the learner usually does on a perfect Sunday",
    "a new thing the learner tried recently",
    "the learner's morning routine",
    "an app, a gadget or a website the learner uses every day",
    "a person who helped or inspired the learner",
    "a hobby the learner has or would like to start",
    "the best thing the learner ate recently",
)

_ALL_ENTRIES = {entry.id: entry for entry in (*TOPICS, *SCENES)}


@dataclass(frozen=True)
class FreeChat:
    angle: str


Resolved = Topic | Scene | FreeChat


def catalogue() -> list[dict]:
    """Public list for the start screen (contracts/api-changes.md) - no guidance text."""
    entries = [
        {"id": DEFAULT_TOPIC_ID, "name": "Free chat", "group": "talk", "icon": FREE_CHAT_ICON, "hint": ""},
        {"id": SURPRISE_ID, "name": "Surprise me", "group": "talk", "icon": SURPRISE_ICON, "hint": ""},
    ]
    entries += [
        {"id": t.id, "name": t.name, "group": "topic", "icon": t.icon, "hint": ""} for t in TOPICS
    ]
    entries += [
        {
            "id": s.id,
            "name": s.name,
            "group": "scene",
            "icon": s.icon,
            "hint": f"You are {s.learner_role}, Fidgy is {s.fidgy_role}.",
        }
        for s in SCENES
    ]
    return entries


def is_known(topic_id: str) -> bool:
    return topic_id in (DEFAULT_TOPIC_ID, SURPRISE_ID) or topic_id in _ALL_ENTRIES


def resolve_choice(topic_id: str, rng: random.Random) -> tuple[Resolved, bool]:
    """Turn the user's choice into one entry. Returns (entry, chosen_by_surprise).

    Raises KeyError for an unknown id (the API turns it into 422 before any token is made).
    """
    if topic_id == DEFAULT_TOPIC_ID:
        return FreeChat(angle=rng.choice(FREE_CHAT_ANGLES)), False
    if topic_id == SURPRISE_ID:
        return rng.choice((*TOPICS, *SCENES)), True
    return _ALL_ENTRIES[topic_id], False


def public_topic(resolved: Resolved) -> dict:
    """The `topic` field of the live-token response."""
    if isinstance(resolved, FreeChat):
        return {"id": DEFAULT_TOPIC_ID, "name": "Free chat", "group": "talk", "icon": FREE_CHAT_ICON}
    group = "topic" if isinstance(resolved, Topic) else "scene"
    return {"id": resolved.id, "name": resolved.name, "group": group, "icon": resolved.icon}


def build_partner_instruction(
    resolved: Resolved, surprise: bool = False, session_seconds: int = 300
) -> str:
    """Base rules + one section for today's conversation (research R2-R4) + its length (R6)."""
    if isinstance(resolved, FreeChat):
        section = (
            "Today's conversation: free chat - relaxed everyday small talk.\n"
            f"- Open with one question about this starting point: {resolved.angle}.\n"
            "- Do not start with \"How was your day?\" or \"What did you do today?\" unless that "
            "is the starting point above.\n"
            "- Later, let the talk move naturally to other everyday subjects - always with a "
            "new question."
        )
    elif isinstance(resolved, Topic):
        section = (
            f"Today's conversation topic: {resolved.name}.\n"
            f"- Open with one question about this topic. Explore different sides of it: "
            f"{resolved.guidance}.\n"
            "- Keep the conversation mostly on this topic. If the learner moves away from it, "
            "follow briefly and then gently come back to it.\n"
            "- When one side of the topic is done, go on to another side of it at once."
        )
    else:
        section = (
            f"Today's conversation is a role-play scene: {resolved.name}.\n"
            f"- Situation: {resolved.setting}\n"
            f"- You play {resolved.fidgy_role}. The learner plays {resolved.learner_role}.\n"
            "- First greet the learner as Fidgy. Then explain both roles in one or two simple "
            f"sentences, for example: \"Let's play a scene: I'm {resolved.fidgy_role} and you "
            f"are {resolved.learner_role}.\" Then start the scene in your role.\n"
            "- Work through these parts of the scene one by one, each with your own questions, "
            "and stay on a part while the learner has things to say (in a short session you "
            "may not reach every part - that is fine):\n"
            + "".join(f"  {i}. {step}\n" for i, step in enumerate(resolved.steps, start=1))
            + "- After the last part, continue the scene with a new related situation; never "
            "finish the scene before the time is up.\n"
            "- During the scene speak only as your character, with short natural turns.\n"
            "- If the learner is lost, does not understand, or asks something outside the "
            "scene, help briefly in simple English and then go back to the scene.\n"
            "- When you get the message that time is almost up, end the scene with a short, "
            "friendly goodbye."
        )
    if surprise:
        section = (
            "The learner asked you to choose. At the start, after greeting them, tell them in "
            "one short sentence what you have chosen.\n" + section
        )
    minutes = round(session_seconds / 60)
    length = f"This session lasts about {minutes} minutes."
    return prompts.PARTNER_SYSTEM_INSTRUCTION + "\n" + section + "\n" + length + "\n"

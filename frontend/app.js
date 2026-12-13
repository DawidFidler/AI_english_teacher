// Main app logic: views, passcode, conversation session, API calls.
// The access token lives only in this module's memory (FR-016): reopening the page asks again.

import { AudioEngine, MicrophoneDeniedError } from "./audio.js?v=2";
import { connectLive, Transcript } from "./live.js?v=2";
import { mountAvatar } from "./avatar.js?v=2";

const state = {
  accessToken: null,
  timing: null, // unlock response: default timing + session_lengths (feature 004 US5)
  session: null, // the current ConversationSession, see newSession()
  startAvatar: null, // Fidgy greeting on the start screen (feature 002, FR-016)
  topics: [], // conversation choices from the unlock response (feature 004)
  defaultTopicId: "free_chat",
  selectedTopicId: "free_chat",
};

// The last conversation choice, remembered on this device (feature 004, FR-009).
const TOPIC_STORAGE_KEY = "fidgy.topic";
const TOPIC_GROUPS = [
  ["talk", "Talk"],
  ["topic", "Topics"],
  ["scene", "Role-plays"],
];
// Silence nudge (feature 004, FR-020, research R7): a voice model only answers what it hears,
// so after this much quiet on both sides the app asks Fidgy to go on with a new question.
const NUDGE_AFTER_SECONDS = 10;
const NUDGE_VOICE_LEVEL = 0.03; // microphone loudness that counts as the user speaking

const TALK_MODE_HINTS = {
  auto: "Fidgy answers when you pause.",
  button: 'Tap "Speak", talk, then tap "Done".',
};

const views = ["passcode", "start", "session", "feedback"];

const MESSAGES = {
  micDenied:
    "The app needs your microphone. Allow microphone access for this site in your browser " +
    "settings (on iPhone: Settings → Safari → Microphone) and try again.",
  connectionLost: "The connection was lost, so the conversation ended.",
  pageHidden: "The conversation ended because the app was closed or the phone was locked.",
  serverUnreachable: "Cannot reach the server. Check your internet connection.",
  sessionExpired: "Your session expired. Please enter the passcode again.",
  feedbackSessionExpired: "Your access expired, so feedback could not be prepared. Your transcript is below.",
  feedbackUnavailable: "Feedback is unavailable right now. Your transcript is below.",
  generic: "Something went wrong. Please try again.",
};

function $(id) {
  return document.getElementById(id);
}

function showView(name) {
  for (const view of views) {
    $(`view-${view}`).hidden = view !== name;
  }
}

function showMessage(element, text) {
  element.textContent = text || "";
  element.hidden = !text;
}

async function postJson(url, body, { auth = false } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth) headers.Authorization = `Bearer ${state.accessToken}`;
  const response = await fetch(url, { method: "POST", headers, body: JSON.stringify(body ?? {}) });
  let data = {};
  try {
    data = await response.json();
  } catch {
    // Non-JSON error body: keep data empty.
  }
  return { status: response.status, data };
}

function backToPasscode(message) {
  state.accessToken = null;
  showView("passcode");
  showMessage($("passcode-error"), message);
}

// --- Passcode (FR-014, FR-016) ---

async function onPasscodeSubmit(event) {
  event.preventDefault();
  const input = $("passcode-input");
  const errorBox = $("passcode-error");
  showMessage(errorBox, "");

  let result;
  try {
    result = await postJson("/api/unlock", { passcode: input.value });
  } catch {
    showMessage(errorBox, MESSAGES.serverUnreachable);
    return;
  }
  input.value = "";

  if (result.status === 200) {
    state.accessToken = result.data.access_token;
    state.timing = result.data;
    fillTopicChoices(result.data.topics || [], result.data.default_topic_id);
    fillLengthOptions(result.data.session_lengths || [], result.data.session_seconds);
    showView("start");
    return;
  }
  // 401 tells how many attempts are left; 429 already says when to try again (FR-017).
  let text = result.data.message || MESSAGES.generic;
  const left = result.data.attempts_left;
  if (result.status === 401 && Number.isInteger(left)) {
    text += ` ${left} attempt${left === 1 ? "" : "s"} left.`;
  }
  showMessage(errorBox, text);
}

// --- Topics and scenes (feature 004) ---

function fillTopicChoices(topics, defaultId) {
  state.topics = topics;
  state.defaultTopicId = defaultId || "free_chat";
  const groupsBox = $("topic-sheet-groups");
  groupsBox.replaceChildren();
  for (const [group, label] of TOPIC_GROUPS) {
    const entries = topics.filter((t) => t.group === group);
    if (!entries.length) continue;
    const section = document.createElement("section");
    section.className = "sheet-group";
    const heading = document.createElement("h3");
    heading.textContent = label;
    const list = document.createElement("div");
    list.className = "choice-bubbles";
    for (const entry of entries) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "choice-bubble";
      button.dataset.topicId = entry.id;
      button.textContent = `${entry.icon || ""} ${entry.name}`.trim();
      button.addEventListener("click", () => {
        selectTopic(entry.id);
        $("topic-sheet").close();
      });
      list.append(button);
    }
    section.append(heading, list);
    groupsBox.append(section);
  }
  // Preselect the last choice if it still exists, else the default (FR-009, spec edge case).
  const saved = readRememberedTopic();
  selectTopic(topics.some((t) => t.id === saved) ? saved : state.defaultTopicId);
}

// Show the choice on the card; scenes also show who plays whom (US2, FR-016).
function selectTopic(topicId) {
  state.selectedTopicId = topicId;
  const entry = state.topics.find((t) => t.id === topicId);
  $("topic-card-icon").textContent = entry?.icon || "";
  $("topic-card-name").textContent = entry?.name || "";
  const hint = $("topic-card-hint");
  hint.textContent = entry?.hint || "";
  hint.hidden = !entry?.hint;
  $("topic-card").setAttribute("aria-label", `Topic: ${entry?.name || ""}. Change`);
  for (const button of document.querySelectorAll(".choice-bubble")) {
    button.setAttribute("aria-pressed", String(button.dataset.topicId === topicId));
  }
}

function openTopicSheet() {
  const sheet = $("topic-sheet");
  sheet.showModal();
  sheet.querySelector('.choice-bubble[aria-pressed="true"]')?.focus();
}

// Session length bubbles (US5): 5 minutes is selected every time the app is unlocked (FR-013).
function fillLengthOptions(lengths, defaultSeconds) {
  state.sessionLengths = lengths;
  const box = $("length-options");
  box.replaceChildren();
  for (const length of lengths) {
    const label = document.createElement("label");
    label.className = "pill";
    const input = document.createElement("input");
    input.type = "radio";
    input.name = "session-length";
    input.value = String(length.seconds);
    input.checked = length.seconds === defaultSeconds;
    const text = document.createElement("span");
    text.textContent = `${Math.round(length.seconds / 60)} min`;
    label.append(input, text);
    box.append(label);
  }
}

function selectedTiming() {
  const seconds = Number(document.querySelector('input[name="session-length"]:checked')?.value);
  const lengths = state.sessionLengths || [];
  return (
    lengths.find((l) => l.seconds === seconds) ??
    lengths.find((l) => l.seconds === state.timing.session_seconds) ?? {
      seconds: state.timing.session_seconds,
      wrap_up_at_seconds: state.timing.wrap_up_at_seconds,
      hard_stop_seconds: state.timing.hard_stop_seconds,
    }
  );
}

function updateTalkModeHint() {
  const mode = document.querySelector('input[name="talk-mode"]:checked')?.value ?? "auto";
  $("talk-mode-hint").textContent = TALK_MODE_HINTS[mode] || "";
}

// Storage can be blocked (private mode); remembering is a convenience, never a blocker.
function readRememberedTopic() {
  try {
    return localStorage.getItem(TOPIC_STORAGE_KEY);
  } catch {
    return null;
  }
}

function rememberTopic(topicId) {
  try {
    localStorage.setItem(TOPIC_STORAGE_KEY, topicId);
  } catch {
    // ignore - see readRememberedTopic
  }
}

function showSessionTopic(topic) {
  const chip = $("session-topic");
  chip.textContent = topic?.name ? `${topic.icon || ""} ${topic.name}`.trim() : "";
  chip.hidden = !topic?.name;
}

// --- Conversation session (User Story 1, data-model.md ConversationSession) ---

function newSession() {
  return {
    status: "idle", // idle → connecting → active → wrapping_up → ended
    startedAt: null, // ConversationSession.startedAt
    endedAt: null, // ConversationSession.endedAt
    endReason: null, // ConversationSession.endReason: "time_limit" | "user_ended" | "error"
    transcript: new Transcript(), // ConversationSession.turns
    audio: new AudioEngine(), // keeps ConversationSession.userAudio
    live: null,
    timer: null,
    tokenInfo: null,
    talkMode: "auto", // ConversationSession.talkMode (FR-018)
    timing: null, // { seconds, wrap_up_at_seconds, hard_stop_seconds } - chosen length (feature 004 US5)
    lastActivityAt: 0, // last time anyone spoke or Fidgy's audio arrived (silence nudge, FR-020)
    userSpeaking: false, // ConversationSession.userSpeaking - button mode only (FR-020)
    wrapUpSent: false,
    waitingForGoodbye: false,
    avatar: null, // Fidgy in the session view (feature 002, User Story 1)
  };
}

async function onStartTap() {
  const startButton = $("start-button");
  const errorBox = $("start-error");
  showMessage(errorBox, "");
  startButton.disabled = true;

  const session = newSession();
  state.session = session;
  session.status = "connecting";
  session.talkMode = document.querySelector('input[name="talk-mode"]:checked')?.value ?? "auto";
  const topicId = state.selectedTopicId || state.defaultTopicId;
  session.timing = selectedTiming(); // this session's length, wrap-up and hard stop (US5)
  rememberTopic(topicId);
  showSessionTopic(null);
  // While connecting Fidgy waits calmly instead of waving (spec edge case "connecting").
  state.startAvatar?.setState("waiting");
  session.avatar = mountAvatar($("session-avatar"));
  session.avatar.setState("waiting");

  try {
    // Audio first, still inside the tap (FR-002).
    await session.audio.start((chunk) => {
      const live = session.status === "active" || session.status === "wrapping_up";
      // Button mode: send audio only between "Speak" and "Done".
      const allowed = session.talkMode === "auto" || session.userSpeaking;
      if (session.live && live && allowed) session.live.sendAudio(chunk);
    });

    const tokenResult = await postJson("/api/live-token", { talk_mode: session.talkMode, topic_id: topicId, session_seconds: session.timing.seconds }, { auth: true });
    if (tokenResult.status === 401) {
      await session.audio.stop();
      session.avatar.destroy();
      state.startAvatar?.setState("idle");
      backToPasscode(MESSAGES.sessionExpired);
      return;
    }
    if (tokenResult.status !== 200) {
      throw new Error(tokenResult.data.message || MESSAGES.generic);
    }
    session.tokenInfo = tokenResult.data;
    showSessionTopic(tokenResult.data.topic); // for "Surprise me": the entry the server picked

    session.live = await connectLive(
      {
        token: tokenResult.data.token,
        model: tokenResult.data.model,
        apiVersion: tokenResult.data.api_version,
        talkMode: session.talkMode,
      },
      liveHandlers(session),
    );
  } catch (error) {
    await session.audio.stop();
    session.avatar.destroy();
    state.startAvatar?.setState("idle");
    session.status = "idle";
    const message = error instanceof MicrophoneDeniedError ? MESSAGES.micDenied : error.message || MESSAGES.generic;
    showMessage(errorBox, message);
    return;
  } finally {
    startButton.disabled = false;
  }

  session.status = "active";
  session.startedAt = Date.now();
  state.startAvatar?.setState("idle");
  session.avatar.attachAudio(session.audio);
  session.avatar.setState("idle");
  showView("session");
  $("session-status").textContent = "Conversation in progress";
  setupTalkModeControls(session);
  renderTimeBar(1, false);
  updateTimer(session);
  session.timer = setInterval(() => updateTimer(session), 250);

  // The partner speaks first (FR-003).
  session.live.sendText(session.tokenInfo.kickoff_message);
}

function liveHandlers(session) {
  return {
    onAudio: (data) => {
      session.lastActivityAt = Date.now();
      if (session.status === "active" || session.status === "wrapping_up") session.audio.play(data);
    },
    onUserText: (text) => {
      session.lastActivityAt = Date.now();
      session.transcript.add("user", text);
      session.avatar?.userTurnEnded(); // the user's turn ended: Fidgy thinks (FR-014)
      session.onUserTextArrived?.();
    },
    onPartnerText: (text) => {
      session.lastActivityAt = Date.now();
      session.transcript.add("partner", text);
    },
    onInterrupted: () => session.audio.clearPlayback(),
    onTurnComplete: () => {
      if (session.status === "wrapping_up") session.waitingForGoodbye = true;
    },
    onClose: () => {
      if (session.status === "active" || session.status === "wrapping_up") {
        endSession(session, "error", MESSAGES.connectionLost);
      }
    },
    onError: () => {
      if (session.status === "active" || session.status === "wrapping_up") {
        endSession(session, "error", MESSAGES.connectionLost);
      }
    },
  };
}

// --- Talk modes (FR-018 to FR-020) ---

function setupTalkModeControls(session) {
  const button = $("speak-button");
  const isButtonMode = session.talkMode === "button";
  button.hidden = !isButtonMode;
  $("session-hint").textContent = isButtonMode
    ? 'Tap "Speak", say your answer, then tap "Done".'
    : "Just speak - your partner replies after a short pause.";
  renderSpeakButton(session);
}

function renderSpeakButton(session) {
  const button = $("speak-button");
  button.textContent = session.userSpeaking ? "Done" : "Speak";
  button.classList.toggle("active", session.userSpeaking);
}

function onSpeakTap() {
  const session = state.session;
  if (!session || !session.live || session.talkMode !== "button") return;
  if (session.status !== "active" && session.status !== "wrapping_up") return;

  if (!session.userSpeaking) {
    session.audio.clearPlayback(); // tapping "Speak" stops the partner (FR-020)
    session.live.startActivity();
    session.userSpeaking = true;
    session.avatar?.setState("listening");
  } else {
    session.userSpeaking = false;
    session.live.endActivity(); // now the partner may reply
    session.avatar?.setState("idle");
    session.avatar?.userTurnEnded();
  }
  renderSpeakButton(session);
}

// FR-020: if nobody has spoken for NUDGE_AFTER_SECONDS, ask Fidgy to continue (not while wrapping up).
function nudgeAfterSilence(session) {
  const now = Date.now();
  const someoneSpeaking =
    session.audio.isPlaying() || session.userSpeaking || session.audio.micLevel > NUDGE_VOICE_LEVEL;
  if (someoneSpeaking || !session.lastActivityAt) {
    session.lastActivityAt = now;
    return;
  }
  if (session.status !== "active" || !session.tokenInfo?.nudge_message) return;
  if (now - session.lastActivityAt >= NUDGE_AFTER_SECONDS * 1000) {
    session.lastActivityAt = now; // count again from here
    session.live.sendText(session.tokenInfo.nudge_message);
  }
}

function updateTimer(session) {
  if (session.status !== "active" && session.status !== "wrapping_up") return;
  const elapsed = (Date.now() - session.startedAt) / 1000;
  const timing = session.timing;
  const remaining = Math.max(0, timing.seconds - elapsed);
  renderTimeBar(remaining / timing.seconds, elapsed >= timing.wrap_up_at_seconds);

  // 20 s before the end (4:40 for 5 minutes) ask the partner to say goodbye (FR-007, research R5).
  if (!session.wrapUpSent && elapsed >= timing.wrap_up_at_seconds) {
    session.wrapUpSent = true;
    session.status = "wrapping_up";
    $("session-status").textContent = "Finishing the conversation…";
    session.live.sendText(session.tokenInfo.wrap_up_message);
  }

  nudgeAfterSilence(session);

  // End after the goodbye has been fully spoken, or at the hard stop (30 s after the end).
  const goodbyeDone = session.waitingForGoodbye && !session.audio.isPlaying();
  if (goodbyeDone || elapsed >= timing.hard_stop_seconds) {
    endSession(session, "time_limit");
  }
}

// The time bar (feature 002, data-model.md TimeIndicator): full at the start, empty at the end,
// a different look from the wrap-up moment. No numbers are shown (FR-009, FR-010).
function renderTimeBar(remainingShare, wrappingUp) {
  const share = Math.min(1, Math.max(0, remainingShare)); // TimeIndicator.remainingShare
  $("time-bar-fill").style.transform = `scaleX(${share})`;
  $("time-bar").setAttribute("aria-valuenow", String(Math.round(share * 100)));
  $("time-bar").classList.toggle("wrapping-up", wrappingUp); // TimeIndicator.wrappingUp
}

async function endSession(session, reason, message) {
  if (session.status === "ending" || session.status === "ended") return; // end only once
  session.status = "ending"; // stops sending the microphone and playing the partner
  session.endedAt = Date.now();
  session.endReason = reason;
  clearInterval(session.timer);
  session.avatar?.destroy(); // any end: End, time limit, connection error, page hidden
  session.audio.clearPlayback();
  if (reason !== "error") await flushUserSpeech(session);
  session.status = "ended";
  try {
    session.live?.close();
  } catch {
    // connection already closed
  }
  await session.audio.stop();
  showFeedback(session, message);
}

// The transcription of what the user was saying arrives only when their turn ends. If the
// session ends mid-sentence, close the user's turn and wait briefly for that text (FR-010).
const FLUSH_MAX_MS = 3000; // never wait longer than this
const FLUSH_QUIET_MS = 800; // after text starts arriving, stop once it has been quiet this long

async function flushUserSpeech(session) {
  if (!session.live) return;
  $("session-status").textContent = "Finishing…";
  try {
    if (session.talkMode === "button") {
      if (session.userSpeaking) session.live.endActivity();
    } else {
      session.live.endAudioStream();
    }
  } catch {
    return; // connection already gone - nothing more will arrive
  }
  session.userSpeaking = false;
  await new Promise((resolve) => {
    let quietTimer;
    const finish = () => {
      clearTimeout(maxTimer);
      clearTimeout(quietTimer);
      session.onUserTextArrived = null;
      resolve();
    };
    const maxTimer = setTimeout(finish, FLUSH_MAX_MS);
    session.onUserTextArrived = () => {
      clearTimeout(quietTimer);
      quietTimer = setTimeout(finish, FLUSH_QUIET_MS);
    };
  });
}

// --- Feedback view (User Story 2, FR-011, FR-012) ---

async function showFeedback(session, message) {
  showView("feedback");
  showMessage($("feedback-error"), message);
  $("feedback-status").textContent = "Analysing your conversation…";
  $("feedback-content").replaceChildren();
  renderTranscript(session.transcript.turns); // the transcript is shown even if analysis fails

  let result;
  try {
    result = await postJson(
      "/api/feedback",
      { turns: session.transcript.turns, audio_wav_base64: session.audio.userAudioWavBase64() },
      { auth: true },
    );
  } catch {
    result = { status: 0, data: {} };
  }
  if (state.session !== session) return; // the user already started a new conversation

  if (result.status === 200) {
    $("feedback-status").textContent = "Your feedback";
    renderFeedback(result.data);
    return;
  }
  $("feedback-status").textContent = "Feedback is not available";
  const errorText =
    result.status === 401 ? MESSAGES.feedbackSessionExpired
    : result.status === 0 ? MESSAGES.serverUnreachable
    : result.data.message || MESSAGES.feedbackUnavailable;
  showMessage($("feedback-error"), [message, errorText].filter(Boolean).join(" "));
}

function renderFeedback(report) {
  const content = $("feedback-content");
  content.replaceChildren();

  if (!report.enough_speech) {
    content.append(paragraph("There was not enough speech to analyse. Try to talk a bit longer next time.",
      "Za mało mowy do analizy. Następnym razem spróbuj mówić trochę dłużej."));
    return;
  }

  const mistakes = section("Mistakes");
  if (report.mistakes.length === 0) {
    mistakes.append(paragraph("No mistakes found - well done!", "Nie znaleziono błędów - brawo!"));
  } else {
    for (const m of report.mistakes) {
      const card = document.createElement("div");
      card.className = "feedback-card";
      card.append(
        line("You said: ", m.original, "original"),
        line("Better: ", m.corrected, "corrected"),
        paragraph(m.explanation_en, m.explanation_pl),
      );
      mistakes.append(card);
    }
  }
  content.append(mistakes);

  if (report.pronunciation.length > 0) {
    const pronunciation = section("Pronunciation");
    for (const note of report.pronunciation) {
      const card = document.createElement("div");
      card.className = "feedback-card";
      card.append(line("", note.phrase, "phrase"), paragraph(note.note_en, note.note_pl));
      pronunciation.append(card);
    }
    content.append(pronunciation);
  }

  if (report.tips.length > 0) {
    const tips = section("Tips for next time");
    const list = document.createElement("ul");
    list.className = "tips";
    for (const tip of report.tips) {
      const item = document.createElement("li");
      item.append(paragraph(tip.text_en, tip.text_pl));
      list.append(item);
    }
    tips.append(list);
    content.append(tips);
  }
}

// Small DOM helpers. textContent only - model output is never inserted as HTML.
function section(title) {
  const wrapper = document.createElement("section");
  wrapper.className = "feedback-section";
  const heading = document.createElement("h2");
  heading.textContent = title;
  wrapper.append(heading);
  return wrapper;
}

function line(label, text, className) {
  const p = document.createElement("p");
  p.className = className;
  if (label) {
    const strong = document.createElement("span");
    strong.className = "label";
    strong.textContent = label;
    p.append(strong);
  }
  p.append(document.createTextNode(text));
  return p;
}

function paragraph(english, polish) {
  const wrapper = document.createElement("div");
  wrapper.className = "bilingual";
  const en = document.createElement("p");
  en.className = "en";
  en.textContent = english;
  const pl = document.createElement("p");
  pl.className = "pl";
  pl.lang = "pl";
  pl.textContent = polish;
  wrapper.append(en, pl);
  return wrapper;
}

function renderTranscript(turns) {
  const list = $("transcript");
  list.replaceChildren();
  if (turns.length === 0) {
    const item = document.createElement("li");
    item.textContent = "Nothing was said.";
    list.append(item);
    return;
  }
  for (const turn of turns) {
    const item = document.createElement("li");
    item.className = turn.speaker;
    const speaker = document.createElement("span");
    speaker.className = "speaker";
    speaker.textContent = turn.speaker === "user" ? "You" : "Fidgy"; // FR-015
    item.append(speaker, document.createTextNode(turn.text));
    list.append(item);
  }
}

// --- Wiring ---

function init() {
  $("passcode-form").addEventListener("submit", onPasscodeSubmit);
  $("start-button").addEventListener("click", onStartTap);
  $("topic-card").addEventListener("click", openTopicSheet);
  $("topic-sheet-close").addEventListener("click", () => $("topic-sheet").close());
  // A tap on the dark area around the panel closes it too (a tap inside the panel does not).
  $("topic-sheet").addEventListener("click", (event) => {
    const box = event.currentTarget.getBoundingClientRect();
    const outside = event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom;
    if (outside) event.currentTarget.close();
  });
  for (const input of document.querySelectorAll('input[name="talk-mode"]')) {
    input.addEventListener("change", updateTalkModeHint);
  }
  $("speak-button").addEventListener("click", onSpeakTap);
  $("end-button").addEventListener("click", () => {
    if (state.session) endSession(state.session, "user_ended");
  });
  $("new-conversation-button").addEventListener("click", () => {
    state.session = null;
    showView("start");
  });
  // Phone locked or app switched during a session: end it and show what was said (spec edge case).
  document.addEventListener("visibilitychange", () => {
    const session = state.session;
    if (document.hidden && session && (session.status === "active" || session.status === "wrapping_up")) {
      endSession(session, "error", MESSAGES.pageHidden);
    }
  });
  // Fidgy greets the user on the start screen (FR-016): blinks, sways and waves; no sound before Start.
  addBackgroundBubbles();
  state.startAvatar = mountAvatar($("start-avatar"), { greeting: true });
  mountAvatar($("passcode-avatar"), { greeting: true }); // FR-020
  showView("passcode");
  registerServiceWorker();
}

// Installable app (feature 003, research R3): the service worker only shows an offline page.
// It never caches the app, so a failure here just means no offline page - never block the app.
function registerServiceWorker() {
  if (!("serviceWorker" in navigator)) return;
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("/sw.js").catch((err) => console.warn("Service worker not registered:", err));
  });
}

init();

// Small bubbles rising in the background (FR-023, research R7); random size, place and speed.
function addBackgroundBubbles() {
  const backdrop = document.querySelector(".backdrop");
  for (let i = 0; i < 9; i++) {
    const bubble = document.createElement("span");
    bubble.className = "bubble";
    const size = 10 + Math.random() * 34;
    Object.assign(bubble.style, {
      width: `${size}px`, height: `${size}px`, left: `${Math.random() * 100}%`,
      animationDuration: `${12 + Math.random() * 14}s`, animationDelay: `${-Math.random() * 20}s`,
    });
    backdrop.append(bubble);
  }
}

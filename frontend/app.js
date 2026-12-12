// Main app logic: views, passcode, conversation session, API calls.
// The access token lives only in this module's memory (FR-016): reopening the page asks again.

import { AudioEngine, MicrophoneDeniedError } from "./audio.js";
import { connectLive, Transcript } from "./live.js";

const state = {
  accessToken: null,
  timing: null, // { session_seconds, wrap_up_at_seconds, hard_stop_seconds }
  session: null, // the current ConversationSession, see newSession()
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
    showView("start");
    return;
  }
  showMessage(errorBox, result.data.message || MESSAGES.generic);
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
    userSpeaking: false, // ConversationSession.userSpeaking - button mode only (FR-020)
    wrapUpSent: false,
    waitingForGoodbye: false,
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

  try {
    // Audio first, still inside the tap (FR-002).
    await session.audio.start((chunk) => {
      const live = session.status === "active" || session.status === "wrapping_up";
      // Button mode: send audio only between "Speak" and "Done".
      const allowed = session.talkMode === "auto" || session.userSpeaking;
      if (session.live && live && allowed) session.live.sendAudio(chunk);
    });

    const tokenResult = await postJson("/api/live-token", { talk_mode: session.talkMode }, { auth: true });
    if (tokenResult.status === 401) {
      await session.audio.stop();
      backToPasscode(MESSAGES.sessionExpired);
      return;
    }
    if (tokenResult.status !== 200) {
      throw new Error(tokenResult.data.message || MESSAGES.generic);
    }
    session.tokenInfo = tokenResult.data;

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
    session.status = "idle";
    const message = error instanceof MicrophoneDeniedError ? MESSAGES.micDenied : error.message || MESSAGES.generic;
    showMessage(errorBox, message);
    return;
  } finally {
    startButton.disabled = false;
  }

  session.status = "active";
  session.startedAt = Date.now();
  showView("session");
  $("session-status").textContent = "Conversation in progress";
  setupTalkModeControls(session);
  updateTimer(session);
  session.timer = setInterval(() => updateTimer(session), 250);

  // The partner speaks first (FR-003).
  session.live.sendText(session.tokenInfo.kickoff_message);
}

function liveHandlers(session) {
  return {
    onAudio: (data) => session.audio.play(data),
    onUserText: (text) => session.transcript.add("user", text),
    onPartnerText: (text) => session.transcript.add("partner", text),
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
  } else {
    session.userSpeaking = false;
    session.live.endActivity(); // now the partner may reply
  }
  renderSpeakButton(session);
}

function updateTimer(session) {
  if (session.status !== "active" && session.status !== "wrapping_up") return;
  const elapsed = (Date.now() - session.startedAt) / 1000;
  const remaining = Math.max(0, state.timing.session_seconds - elapsed);
  $("session-timer").textContent = formatTime(remaining);

  // At 4:40 ask the partner to say goodbye (FR-007, research R5).
  if (!session.wrapUpSent && elapsed >= state.timing.wrap_up_at_seconds) {
    session.wrapUpSent = true;
    session.status = "wrapping_up";
    $("session-status").textContent = "Finishing the conversation…";
    session.live.sendText(session.tokenInfo.wrap_up_message);
  }

  // End after the goodbye has been fully spoken, or at the hard stop (5:30).
  const goodbyeDone = session.waitingForGoodbye && !session.audio.isPlaying();
  if (goodbyeDone || elapsed >= state.timing.hard_stop_seconds) {
    endSession(session, "time_limit");
  }
}

function formatTime(seconds) {
  const whole = Math.ceil(seconds);
  return `${Math.floor(whole / 60)}:${String(whole % 60).padStart(2, "0")}`;
}

async function endSession(session, reason, message) {
  if (session.status === "ended") return; // end only once
  session.status = "ended";
  session.endedAt = Date.now();
  session.endReason = reason;
  clearInterval(session.timer);
  try {
    session.live?.close();
  } catch {
    // connection already closed
  }
  await session.audio.stop();
  showFeedback(session, message);
}

// --- Feedback view (MVP: transcript only; analysis comes with User Story 2) ---

function showFeedback(session, message) {
  showView("feedback");
  showMessage($("feedback-error"), message);
  $("feedback-status").textContent = "Detailed feedback is coming in the next version.";
  $("feedback-content").replaceChildren();
  renderTranscript(session.transcript.turns);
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
    speaker.textContent = turn.speaker === "user" ? "You" : "Partner";
    item.append(speaker, document.createTextNode(turn.text));
    list.append(item);
  }
}

// --- Wiring ---

function init() {
  $("passcode-form").addEventListener("submit", onPasscodeSubmit);
  $("start-button").addEventListener("click", onStartTap);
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
  showView("passcode");
}

init();

// Fidgy, the animated partner avatar (feature 002, User Story 1).
// He is a stack of pixel-aligned image frames (research R5); this module only switches data-* attributes.
// Contract: specs/002-partner-look-and-feel/contracts/ui.md
// States: specs/002-partner-look-and-feel/data-model.md (PartnerState)

export const STATES = ["waiting", "idle", "listening", "thinking", "speaking"];

// Tunable values (plan.md "Central configuration", research R2/R3).
const BLINK_MIN_MS = 2500; // time between blinks: random 2.5-5.5 s (FR-002: at least every 10 s)
const BLINK_MAX_MS = 5500;
const BLINK_DURATION_MS = 140;
const MOUTH_GAIN = 7; // partner voice RMS × gain = mouth level 0-1
const MOUTH_OPEN_THRESHOLD = 0.18; // below: mouth closed
const MOUTH_WIDE_THRESHOLD = 0.55; // above: mouth wide open, between: half open
const MOUTH_ATTACK = 0.6; // how fast the level rises (share per 60 fps frame)
const MOUTH_RELEASE = 0.3; // how fast it falls - closes well within 0.5 s (FR-003)
const FRAME_MS = 1000 / 60; // smoothing is scaled by real frame time, so slow phones behave the same
const MOUTH_MIN_HOLD_MS = 70; // keep a mouth frame at least this long, so it does not flicker
const LISTEN_LEVEL = 0.02; // microphone RMS that counts as the user speaking
const LISTEN_HOLD_MS = 700; // stay "listening" this long after the user's voice was heard
const THINKING_TIMEOUT_MS = 4000; // stop "thinking" if the reply does not come
const WAVE_CYCLE_MS = 5000; // start screen: wave for WAVE_ACTIVE_MS, then rest
const WAVE_ACTIVE_MS = 1800;
const WAVE_STEP_MS = 300; // one hand position of the wave
const HIDDEN_CHECK_MS = 500; // while the avatar is not visible, only check now and then (research R6)

const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

/**
 * Clone Fidgy's image layers (#fidgy-template) into a slot element and return a handle to control him.
 * @param {HTMLElement} slot - an empty element (#start-avatar or #session-avatar)
 * @param {{ greeting?: boolean }} options - greeting: true on the start screen (FR-016)
 */
export function mountAvatar(slot, { greeting = false } = {}) {
  const template = document.getElementById("fidgy-template");
  slot.replaceChildren(template.content.cloneNode(true));
  const root = slot.querySelector(".fidgy");

  const av = {
    manual: "idle", // state set from outside: waiting | listening (button mode) | idle
    engine: null, // AudioEngine, when a session runs
    samples: null, // buffer for the analyser
    level: 0, // smoothed mouth level (data-model.md PartnerState.mouthOpen)
    mouthChangedAt: 0,
    lastTickAt: performance.now(),
    lastUserVoiceAt: -Infinity, // data-model.md PartnerState.lastUserVoiceAt
    thinkingSince: null, // data-model.md PartnerState.thinkingSince
    nextBlinkAt: performance.now() + randomBlinkGap(),
    blinkUntil: 0,
    stopped: false,
    timer: null,
  };

  root.dataset.state = "idle";
  root.dataset.greeting = String(greeting); // data-model.md PartnerState.greeting
  root.dataset.eyes = "open"; // open | blink | thinking | listening
  root.dataset.mouth = "closed"; // closed | half | open
  root.dataset.wave = "0"; // 0 = base frame, 1 / 2 = greeting wave frames

  function computeState(now) {
    // Partner audio wins over everything (data-model.md rules).
    if (av.engine && av.engine.isPlaying()) {
      av.thinkingSince = null;
      return "speaking";
    }
    if (av.manual === "waiting") return "waiting";
    if (av.manual === "listening") return "listening";
    if (av.engine && av.engine.micLevel > LISTEN_LEVEL) av.lastUserVoiceAt = now;
    if (now - av.lastUserVoiceAt < LISTEN_HOLD_MS) return "listening";
    if (av.thinkingSince !== null) {
      if (now - av.thinkingSince < THINKING_TIMEOUT_MS) return "thinking";
      av.thinkingSince = null;
    }
    return "idle";
  }

  function updateMouth(now, state, frames) {
    let target = 0;
    if (state === "speaking" && av.engine?.outputAnalyser) {
      const analyser = av.engine.outputAnalyser;
      if (!av.samples || av.samples.length !== analyser.fftSize) av.samples = new Float32Array(analyser.fftSize);
      analyser.getFloatTimeDomainData(av.samples);
      let sum = 0;
      for (let i = 0; i < av.samples.length; i++) sum += av.samples[i] * av.samples[i];
      target = Math.min(1, Math.sqrt(sum / av.samples.length) * MOUTH_GAIN);
    }
    const perFrame = target > av.level ? MOUTH_ATTACK : MOUTH_RELEASE;
    const speed = 1 - Math.pow(1 - perFrame, frames);
    av.level += (target - av.level) * speed;
    if (state !== "speaking") av.level = 0; // FR-004: mouth still while not speaking

    const mouth = av.level < MOUTH_OPEN_THRESHOLD ? "closed" : av.level < MOUTH_WIDE_THRESHOLD ? "half" : "open";
    if (mouth !== root.dataset.mouth && (mouth === "closed" || now - av.mouthChangedAt >= MOUTH_MIN_HOLD_MS)) {
      root.dataset.mouth = mouth;
      av.mouthChangedAt = now;
    }
  }

  function updateEyes(now, state) {
    if (now >= av.nextBlinkAt) {
      av.blinkUntil = now + BLINK_DURATION_MS;
      av.nextBlinkAt = now + randomBlinkGap();
    }
    let eyes = state === "thinking" || state === "listening" ? state : "open";
    if (now < av.blinkUntil) eyes = "blink";
    root.dataset.eyes = eyes;
  }

  function updateWave(now, state) {
    let frame = "0";
    if (greeting && state === "idle" && !reducedMotion.matches) {
      const t = now % WAVE_CYCLE_MS;
      if (t < WAVE_ACTIVE_MS) frame = Math.floor(t / WAVE_STEP_MS) % 2 === 0 ? "1" : "2";
    }
    root.dataset.wave = frame;
  }

  function tick() {
    if (av.stopped) return;
    // Work only while Fidgy can be seen (research R6); a hidden view has no layout box.
    if (document.hidden || !root.isConnected || root.offsetParent === null) {
      av.timer = setTimeout(tick, HIDDEN_CHECK_MS);
      return;
    }
    const now = performance.now();
    const frames = Math.min(30, (now - av.lastTickAt) / FRAME_MS);
    av.lastTickAt = now;
    const state = computeState(now);
    root.dataset.state = state;
    updateMouth(now, state, frames);
    updateEyes(now, state);
    updateWave(now, state);
    av.timer = requestAnimationFrame(tick);
  }
  tick();

  return {
    root,
    /** Set the state that comes from outside: "waiting", "listening" (button mode) or "idle". */
    setState(state) {
      if (STATES.includes(state)) av.manual = state;
    },
    /** Read playback loudness and microphone level from the AudioEngine. */
    attachAudio(engine) {
      av.engine = engine;
    },
    /** The user finished their turn: show the thinking look until Fidgy replies (FR-014). */
    userTurnEnded() {
      if (av.engine && av.engine.isPlaying()) return; // he is already answering
      av.thinkingSince = performance.now();
      av.lastUserVoiceAt = -Infinity;
    },
    /** Stop animations and timers. */
    destroy() {
      av.stopped = true;
      cancelAnimationFrame(av.timer);
      clearTimeout(av.timer);
      av.engine = null;
      root.dataset.mouth = "closed";
    },
  };
}

function randomBlinkGap() {
  return BLINK_MIN_MS + Math.random() * (BLINK_MAX_MS - BLINK_MIN_MS);
}

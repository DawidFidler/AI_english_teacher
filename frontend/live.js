// Gemini Live connection (research R3): the official SDK, pinned, loaded from a CDN.
import { GoogleGenAI, Modality } from "https://cdn.jsdelivr.net/npm/@google/genai@3.9.0/+esm";

// Builds the transcript (data-model.md ConversationSession.turns) from transcription fragments.
// Consecutive fragments from the same speaker are merged into one TranscriptTurn.
export class Transcript {
  constructor() {
    this.turns = []; // [{ speaker: "user" | "partner", text }]
  }

  add(speaker, fragment) {
    if (!fragment) return;
    const last = this.turns[this.turns.length - 1];
    if (last && last.speaker === speaker) {
      last.text = joinFragments(last.text, fragment);
    } else {
      this.turns.push({ speaker, text: fragment.trim() });
    }
  }
}

function joinFragments(text, fragment) {
  if (!text) return fragment.trim();
  // Fragments usually carry their own leading space; add one only if both sides lack it.
  const needsSpace = !/\s$/.test(text) && !/^[\s.,!?;:]/.test(fragment);
  return (text + (needsSpace ? " " : "") + fragment).replace(/\s+/g, " ").trim();
}

// handlers: { onAudio(base64), onUserText(text), onPartnerText(text),
//             onInterrupted(), onTurnComplete(), onClose(event), onError(error) }
export async function connectLive({ token, model, apiVersion, talkMode }, handlers) {
  const ai = new GoogleGenAI({ apiKey: token, httpOptions: { apiVersion } });

  const session = await ai.live.connect({
    model,
    // Must match the settings locked into the token by the server.
    config: {
      responseModalities: [Modality.AUDIO],
      inputAudioTranscription: {},
      outputAudioTranscription: {},
      // Button mode: the app marks the user's turn itself (research R12).
      ...(talkMode === "button" ? { realtimeInputConfig: { automaticActivityDetection: { disabled: true } } } : {}),
    },
    callbacks: {
      onopen: () => {},
      onmessage: (message) => handleMessage(message, handlers),
      onerror: (error) => handlers.onError(error),
      onclose: (event) => handlers.onClose(event),
    },
  });

  return {
    sendAudio(base64Pcm16k) {
      session.sendRealtimeInput({ audio: { data: base64Pcm16k, mimeType: "audio/pcm;rate=16000" } });
    },
    // Button mode only: the user starts / finishes their turn (FR-020).
    startActivity() {
      session.sendRealtimeInput({ activityStart: {} });
    },
    endActivity() {
      session.sendRealtimeInput({ activityEnd: {} });
    },
    // Automatic mode: tell Gemini no more audio is coming, so it finishes the user's turn.
    endAudioStream() {
      session.sendRealtimeInput({ audioStreamEnd: true });
    },
    sendText(text) {
      session.sendClientContent({ turns: [{ role: "user", parts: [{ text }] }], turnComplete: true });
    },
    close() {
      session.close();
    },
  };
}

function handleMessage(message, handlers) {
  const content = message.serverContent;
  if (!content) return;

  if (content.interrupted) handlers.onInterrupted();

  for (const part of content.modelTurn?.parts ?? []) {
    const data = part.inlineData;
    if (data && data.data && (data.mimeType ?? "").startsWith("audio/")) handlers.onAudio(data.data);
  }

  if (content.inputTranscription?.text) handlers.onUserText(content.inputTranscription.text);
  if (content.outputTranscription?.text) handlers.onPartnerText(content.outputTranscription.text);

  if (content.turnComplete) handlers.onTurnComplete();
}

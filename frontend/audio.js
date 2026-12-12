// Microphone capture and voice playback (research R4).
// Input to Gemini: 16 kHz, 16-bit little-endian PCM. Output from Gemini: 24 kHz PCM.

const INPUT_RATE = 16000;
const OUTPUT_RATE = 24000;
const CHUNK_SAMPLES = INPUT_RATE / 10; // ~100 ms per chunk sent to Gemini

export class MicrophoneDeniedError extends Error {}

export class AudioEngine {
  constructor() {
    this.context = null;
    this.stream = null;
    this.workletNode = null;
    this.onChunk = null; // callback(base64Pcm16k)
    this.pending = []; // samples waiting to fill the next chunk
    this.userPcm = []; // Int16Array chunks: the user's whole session (ConversationSession.userAudio)
    this.playbackSources = new Set();
    this.nextPlayTime = 0;
    this.outputAnalyser = null; // partner voice loudness for Fidgy's mouth (feature 002, research R2)
    this.micLevel = 0; // latest microphone loudness 0-1, for the listening look (research R3)
  }

  // MUST be called directly inside a tap handler (FR-002): iOS only allows audio after a user gesture.
  async start(onChunk) {
    this.onChunk = onChunk;
    // Create the context synchronously, before any await, so it counts as user-initiated.
    this.context = new AudioContext();
    if (navigator.audioSession) {
      // Safari: allow speaking and listening at the same time through the speaker.
      navigator.audioSession.type = "play-and-record";
    }
    await this.context.resume();

    // Every partner chunk plays through this analyser, so the mouth follows exactly what is heard.
    this.outputAnalyser = this.context.createAnalyser();
    this.outputAnalyser.fftSize = 512;
    this.outputAnalyser.connect(this.context.destination);

    try {
      this.stream = await navigator.mediaDevices.getUserMedia({
        audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true, autoGainControl: true },
      });
    } catch (error) {
      await this.stop();
      if (error && (error.name === "NotAllowedError" || error.name === "SecurityError")) {
        throw new MicrophoneDeniedError(error.message);
      }
      throw error;
    }

    await this.context.audioWorklet.addModule("pcm-worklet.js");
    const source = this.context.createMediaStreamSource(this.stream);
    this.workletNode = new AudioWorkletNode(this.context, "pcm-capture");
    this.workletNode.port.onmessage = (event) => this.#handleFrames(event.data);

    // The worklet must be connected to the output to keep running; a muted gain avoids echo.
    const mute = this.context.createGain();
    mute.gain.value = 0;
    source.connect(this.workletNode).connect(mute).connect(this.context.destination);
  }

  #handleFrames(frames) {
    let sum = 0;
    for (let i = 0; i < frames.length; i++) sum += frames[i] * frames[i];
    this.micLevel = Math.sqrt(sum / Math.max(1, frames.length));
    const samples = downsample(frames, this.context.sampleRate, INPUT_RATE);
    for (const sample of samples) this.pending.push(sample);
    while (this.pending.length >= CHUNK_SAMPLES) {
      const chunk = floatToInt16(this.pending.splice(0, CHUNK_SAMPLES));
      this.userPcm.push(chunk);
      if (this.onChunk) this.onChunk(bytesToBase64(new Uint8Array(chunk.buffer)));
    }
  }

  // Queue one 24 kHz PCM chunk from Gemini so chunks play back-to-back without gaps.
  play(base64Pcm) {
    if (!this.context) return;
    const int16 = new Int16Array(base64ToBytes(base64Pcm).buffer);
    const buffer = this.context.createBuffer(1, int16.length, OUTPUT_RATE);
    const channel = buffer.getChannelData(0);
    for (let i = 0; i < int16.length; i++) channel[i] = int16[i] / 32768;

    const source = this.context.createBufferSource();
    source.buffer = buffer;
    source.connect(this.outputAnalyser ?? this.context.destination);
    const startAt = Math.max(this.context.currentTime, this.nextPlayTime);
    source.start(startAt);
    this.nextPlayTime = startAt + buffer.duration;
    this.playbackSources.add(source);
    source.onended = () => this.playbackSources.delete(source);
  }

  // The user started talking over the partner: stop its voice immediately.
  clearPlayback() {
    for (const source of this.playbackSources) {
      try {
        source.stop();
      } catch {
        // already stopped
      }
    }
    this.playbackSources.clear();
    this.nextPlayTime = 0;
  }

  isPlaying() {
    return Boolean(this.context) && this.context.currentTime < this.nextPlayTime;
  }

  // Stop microphone and audio; the recorded user audio is kept for feedback.
  async stop() {
    this.clearPlayback();
    if (this.workletNode) this.workletNode.port.onmessage = null;
    if (this.stream) for (const track of this.stream.getTracks()) track.stop();
    if (this.context && this.context.state !== "closed") await this.context.close();
    this.stream = null;
    this.workletNode = null;
    this.context = null;
    this.outputAnalyser = null;
    this.micLevel = 0;
  }

  // 16 kHz mono 16-bit WAV of everything the user said (sent for feedback in User Story 2).
  userAudioWavBase64() {
    return bytesToBase64(encodeWav(this.userPcm, INPUT_RATE));
  }
}

// --- helpers ---

function downsample(input, fromRate, toRate) {
  if (fromRate === toRate) return input;
  const ratio = fromRate / toRate;
  const length = Math.floor(input.length / ratio);
  const output = new Float32Array(length);
  for (let i = 0; i < length; i++) {
    // Average the input samples that fall into this output sample (simple low-pass).
    const start = Math.floor(i * ratio);
    const end = Math.min(Math.floor((i + 1) * ratio), input.length);
    let sum = 0;
    for (let j = start; j < end; j++) sum += input[j];
    output[i] = sum / Math.max(1, end - start);
  }
  return output;
}

function floatToInt16(samples) {
  const output = new Int16Array(samples.length);
  for (let i = 0; i < samples.length; i++) {
    const s = Math.max(-1, Math.min(1, samples[i]));
    output[i] = s < 0 ? s * 0x8000 : s * 0x7fff;
  }
  return output;
}

function encodeWav(chunks, sampleRate) {
  const totalSamples = chunks.reduce((sum, chunk) => sum + chunk.length, 0);
  const dataBytes = totalSamples * 2;
  const view = new DataView(new ArrayBuffer(44 + dataBytes));
  const writeText = (offset, text) => {
    for (let i = 0; i < text.length; i++) view.setUint8(offset + i, text.charCodeAt(i));
  };
  writeText(0, "RIFF");
  view.setUint32(4, 36 + dataBytes, true);
  writeText(8, "WAVE");
  writeText(12, "fmt ");
  view.setUint32(16, 16, true); // fmt chunk size
  view.setUint16(20, 1, true); // PCM
  view.setUint16(22, 1, true); // mono
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true); // byte rate
  view.setUint16(32, 2, true); // block align
  view.setUint16(34, 16, true); // bits per sample
  writeText(36, "data");
  view.setUint32(40, dataBytes, true);
  let offset = 44;
  for (const chunk of chunks) {
    for (let i = 0; i < chunk.length; i++, offset += 2) view.setInt16(offset, chunk[i], true);
  }
  return new Uint8Array(view.buffer);
}

function bytesToBase64(bytes) {
  let binary = "";
  const step = 0x8000; // avoid "too many arguments" on large arrays
  for (let i = 0; i < bytes.length; i += step) {
    binary += String.fromCharCode.apply(null, bytes.subarray(i, i + step));
  }
  return btoa(binary);
}

function base64ToBytes(base64) {
  const binary = atob(base64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
  return bytes;
}

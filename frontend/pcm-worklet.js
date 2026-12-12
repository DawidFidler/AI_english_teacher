// AudioWorklet processor: runs on the audio thread and forwards raw microphone frames
// (Float32, at the AudioContext's sample rate) to the main thread for conversion.

class PcmCaptureProcessor extends AudioWorkletProcessor {
  process(inputs) {
    const channel = inputs[0] && inputs[0][0];
    if (channel && channel.length > 0) {
      // Copy, because the browser reuses the underlying buffer.
      this.port.postMessage(channel.slice(0));
    }
    return true; // keep the processor alive
  }
}

registerProcessor("pcm-capture", PcmCaptureProcessor);

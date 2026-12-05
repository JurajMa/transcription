// Observe the existing recording stream locally; never play or upload samples.
(() => {
  const SILENCE_MS = 5000;
  const MIN_RMS = 0.001; // -60 dBFS: deliberately conservative for quiet voices.

  window.createMicrophoneMonitor = (stream, onSilent) => {
    let context;
    let source;
    let analyser;
    let samples;
    let stopped = false;
    let silent = false;
    let lastSignal = performance.now();
    let signalFrames = 0;
    const tracks = stream.getAudioTracks();

    const report = (value) => {
      if (stopped || value === silent) return;
      silent = value;
      onSilent(value);
    };
    const unavailable = () => report(true);
    const tick = () => {
      if (stopped) return;
      if (!tracks.length || tracks.some(track => track.readyState === "ended" || track.muted || !track.enabled)) {
        signalFrames = 0;
        unavailable();
        return;
      }
      let rms = 0;
      // A suspended AudioContext is not evidence of actual microphone silence.
      // If it cannot run, the indicator warns that input is not being verified.
      if (context?.state === "running" && analyser) {
        analyser.getFloatTimeDomainData(samples);
        let sum = 0;
        for (const value of samples) sum += value * value;
        rms = Math.sqrt(sum / samples.length);
      }
      if (rms >= MIN_RMS) {
        lastSignal = performance.now();
        signalFrames += 1;
        if (signalFrames >= 2) report(false);
      } else {
        signalFrames = 0;
        if (performance.now() - lastSignal >= SILENCE_MS) report(true);
      }
    };

    for (const track of tracks) {
      track.addEventListener("mute", unavailable);
      track.addEventListener("ended", unavailable);
    }
    try {
      const AudioContext = window.AudioContext || window.webkitAudioContext;
      context = new AudioContext();
      analyser = context.createAnalyser();
      analyser.fftSize = 2048;
      samples = new Float32Array(analyser.fftSize);
      source = context.createMediaStreamSource(stream);
      source.connect(analyser); // Intentionally not connected to the speakers.
      void context.resume().catch(() => {});
    } catch {
      // Recording continues; the same five-second warning covers unavailable monitoring.
    }
    const timer = setInterval(tick, 250);
    tick();

    return {
      unavailable,
      stop() {
        if (stopped) return;
        stopped = true;
        clearInterval(timer);
        for (const track of tracks) {
          track.removeEventListener("mute", unavailable);
          track.removeEventListener("ended", unavailable);
        }
        source?.disconnect();
        analyser?.disconnect();
        if (context && context.state !== "closed") void context.close().catch(() => {});
      },
    };
  };
})();

import { useEffect, useRef, useState } from "react";
import { AudioLines, Volume2, VolumeX } from "lucide-react";

// Som ambiente original, sintetizado pelo Web Audio API; não é som real do vácuo.
function startSound(volume) {
  const AudioContext = window.AudioContext || window.webkitAudioContext;
  if (!AudioContext) throw new Error("Seu navegador não oferece áudio ambiente.");
  const ctx = new AudioContext();
  const master = ctx.createGain();
  master.gain.value = volume * .18;
  master.connect(ctx.destination);

  const oscillators = [];
  [55, 82.41, 110].forEach((frequency, i) => {
    const oscillator = ctx.createOscillator();
    oscillator.type = "sine";
    oscillator.frequency.value = frequency;
    const gain = ctx.createGain();
    gain.gain.value = [.12, .045, .025][i];
    oscillator.connect(gain);
    gain.connect(master);
    oscillator.start();
    oscillators.push(oscillator);
  });

  const noiseBuffer = ctx.createBuffer(1, ctx.sampleRate * 4, ctx.sampleRate);
  const samples = noiseBuffer.getChannelData(0);
  let brown = 0;
  for (let i = 0; i < samples.length; i++) {
    brown = (brown + .018 * (Math.random() * 2 - 1)) / 1.018;
    samples[i] = brown * 2.4;
  }
  const noise = ctx.createBufferSource();
  noise.buffer = noiseBuffer;
  noise.loop = true;
  const filter = ctx.createBiquadFilter();
  filter.type = "lowpass";
  filter.frequency.value = 350;
  const noiseGain = ctx.createGain();
  noiseGain.gain.value = .22;
  noise.connect(filter);
  filter.connect(noiseGain);
  noiseGain.connect(master);
  noise.start();

  // Modulação suave da profundidade, sem batidas ou mudanças bruscas.
  const lfo = ctx.createOscillator();
  lfo.frequency.value = .075;
  const lfoGain = ctx.createGain();
  lfoGain.gain.value = .055;
  lfo.connect(lfoGain);
  lfoGain.connect(noiseGain.gain);
  lfo.start();

  return {
    ctx, master,
    async stop() {
      [...oscillators, noise, lfo].forEach(source => { try { source.stop(); } catch {} });
      if (ctx.state !== "closed") await ctx.close();
    },
  };
}

export default function SpaceSound() {
  const sound = useRef(null);
  const [playing, setPlaying] = useState(false);
  const [volume, setVolume] = useState(.4);
  const [error, setError] = useState("");
  async function stop() {
    const current = sound.current;
    sound.current = null;
    setPlaying(false);
    if (current) await current.stop().catch(() => {});
  }
  async function toggle() {
    if (sound.current) { await stop(); return; }
    setError("");
    try {
      const current = startSound(volume);
      sound.current = current;
      setPlaying(true);
      await current.ctx.resume();
    } catch {
      await stop();
      setError("Áudio indisponível neste navegador.");
    }
  }
  useEffect(() => {
    const onHidden = () => { if (document.hidden) stop(); };
    document.addEventListener("visibilitychange", onHidden);
    return () => {
      document.removeEventListener("visibilitychange", onHidden);
      const current = sound.current;
      sound.current = null;
      current?.stop().catch(() => {});
    };
  }, []);
  useEffect(() => {
    if (sound.current) sound.current.master.gain.setTargetAtTime(volume * .18, sound.current.ctx.currentTime, .15);
  }, [volume]);
  return <section className="sound-card" aria-label="Som ambiente">
    <div className="sound-heading"><span className="sound-icon"><AudioLines size={19}/></span><div><strong>Som espacial</strong><span>{playing ? "Reproduzindo ambiente" : "Ambiente simulado"}</span></div><button className="sound-toggle" onClick={toggle} aria-pressed={playing} aria-label={playing ? "Desligar som ambiente" : "Ativar som ambiente"}>{playing ? <Volume2 size={19}/> : <VolumeX size={19}/>}</button></div>
    {playing && <label className="volume">Volume <input aria-label="Volume do som ambiente" type="range" min="0" max="1" step=".05" value={volume} onChange={e => setVolume(Number(e.target.value))}/></label>}
    {error && <span className="sound-error" role="alert">{error}</span>}
  </section>;
}

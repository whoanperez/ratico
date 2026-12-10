// Sonidos suaves hechos con WebAudio (no hay archivos de audio ni música).
// Se apagan en Ajustes.

let audio = null;
let encendido = true;

function contexto() {
  if (!encendido) return null;
  try {
    if (!audio) {
      const Clase = window.AudioContext || window.webkitAudioContext;
      if (!Clase) return null;
      audio = new Clase();
    }
    if (audio.state === 'suspended') audio.resume();
    return audio;
  } catch { return null; }
}

/** Una nota corta y redonda. */
function nota(frecuencia, cuando = 0, dura = 0.12, volumen = 0.05, onda = 'sine') {
  const c = contexto();
  if (!c) return;
  try {
    const t = c.currentTime + cuando;
    const osc = c.createOscillator(), gan = c.createGain();
    osc.type = onda;
    osc.frequency.setValueAtTime(frecuencia, t);
    gan.gain.setValueAtTime(0.0001, t);
    gan.gain.exponentialRampToValueAtTime(volumen, t + 0.012);
    gan.gain.exponentialRampToValueAtTime(0.0001, t + dura);
    osc.connect(gan).connect(c.destination);
    osc.start(t);
    osc.stop(t + dura + 0.03);
  } catch { /* sin sonido: no pasa nada */ }
}

export const sonido = {
  activar(valor) { encendido = !!valor; },
  toque() { nota(520, 0, 0.07, 0.035); },
  poner() { nota(392, 0, 0.09, 0.045, 'triangle'); },
  acierto() { nota(523, 0, 0.14, 0.05); nota(784, 0.09, 0.2, 0.05); },
  no() { nota(196, 0, 0.12, 0.035, 'triangle'); },
  fin() { nota(523, 0, 0.18, 0.05); nota(659, 0.14, 0.18, 0.05); nota(784, 0.28, 0.34, 0.055); },
};

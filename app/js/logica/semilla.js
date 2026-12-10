// Semilla de cada nivel: con el mismo juego, dificultad y número sale siempre el mismo tablero,
// en cualquier aparato. La usan el generador de los niveles base (herramientas/generar_niveles.js)
// y los niveles nuevos que la app crea sola (niveles.js). No cambiar: cambiaría todos los tableros.

export const SEMILLA_BASE = 20261116;

export const semilla = (...partes) => partes.reduce(
  (h, p) => (Math.imul(h ^ (typeof p === 'number' ? p : [...p].reduce((a, c) => a * 31 + c.charCodeAt(0), 7)), 2654435761) >>> 0),
  SEMILLA_BASE,
);

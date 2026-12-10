// Niveles sin fin. Los primeros vienen hechos en datos/ (30 sudokus por dificultad, 30 tableros
// de fichas y 20 sopas por dificultad). Del siguiente en adelante, el motor crea cada nivel en el
// mismo aparato, sin internet, en una fracción de segundo.
//
// Cada nivel nuevo sale de una semilla fija (juego, dificultad y número): el nivel 31 es el mismo
// tablero en cualquier celular y todas las veces que se abra, así que una partida a medias se
// puede retomar y un nivel terminado se puede repetir igual.
//
// Así la app de base nunca se acaba: los cuadernillos traen lo especial del mes, no lo que falta.

import { crearAzar } from './azar.js';
import { semilla } from './semilla.js';
import * as sudoku from './sudoku.js';
import * as solitario from './solitario.js';
import * as sopa from './sopa.js';

const TEMAS = Object.keys(sopa.TEMAS);
const ORDEN_SOPA = Object.keys(sopa.TAMANOS); // facil, medio, dificil

/** Crea un sudoku nuevo con la dificultad pedida (mismo método que los niveles base). */
export function crearSudoku(dificultad, n) {
  let r = null;
  for (let k = 0; !r; k++) r = sudoku.intentarGenerar(crearAzar(semilla('sudoku', dificultad, n, k)), dificultad);
  return { nivel: n, tablero: sudoku.aTexto(r.tablero), solucion: sudoku.aTexto(r.solucion), fijos: r.fijos, nuevo: true };
}

/** Crea un tablero de fichas nuevo: siempre tiene salida. */
export function crearSolitario(n) {
  return { ...solitario.generarNivel(crearAzar(semilla('solitario', n)), solitario.configuracion(n)), nuevo: true };
}

/**
 * Tema de la sopa n: van rotando, y cada dificultad empieza en un tema distinto
 * (fácil corrida 3, medio 6 y difícil 9, igual que en las sopas base: el 21 sigue al 20).
 */
export function temaDeSopa(dificultad, n) {
  return TEMAS[(n - 1 + (ORDEN_SOPA.indexOf(dificultad) + 1) * 3) % TEMAS.length];
}

/** Crea una sopa nueva, con todas las palabras del tema (las base y las de más). */
export function crearSopa(dificultad, n) {
  const tema = temaDeSopa(dificultad, n);
  const palabras = sopa.palabrasDe(tema);
  let r = null;
  for (let k = 0; !r; k++) r = sopa.intentarGenerar(crearAzar(semilla('sopa', dificultad, n, k)), { tema, dificultad, palabras });
  return { nivel: n, ...r, nuevo: true };
}

/**
 * datos: la función que lee datos/<nombre>.json (la de app.js). Devuelve:
 *  - nivel(juego, dificultad, n): el nivel n, hecho o nuevo (promesa).
 *  - base(juego, dificultad): cuántos niveles vienen hechos (promesa). Del siguiente en adelante son nuevos.
 * Para el solitario, la dificultad es 'todos'.
 */
export function crearNiveles(datos) {
  const creados = new Map(); // los niveles nuevos ya creados en esta sesión

  async function lista(juego, dificultad) {
    const d = await datos(juego);
    return juego === 'solitario' ? d : d[dificultad];
  }

  return {
    async base(juego, dificultad = 'todos') {
      return (await lista(juego, dificultad)).length;
    },

    async nivel(juego, dificultad, n) {
      if (!Number.isInteger(n) || n < 1) throw new Error(`Nivel no válido: ${n}`);
      const hechos = await lista(juego, dificultad);
      if (n <= hechos.length) return hechos[n - 1];
      const clave = `${juego}/${dificultad}/${n}`;
      if (!creados.has(clave)) {
        const nuevo = juego === 'sudoku' ? crearSudoku(dificultad, n)
          : juego === 'sopa' ? crearSopa(dificultad, n)
            : crearSolitario(n);
        creados.set(clave, nuevo);
      }
      return creados.get(clave);
    },
  };
}

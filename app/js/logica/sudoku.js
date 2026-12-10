// Sudoku clásico 9×9 (cuadros de 3×3).
// El tablero es un arreglo de 81 números: 0 = casilla vacía, 1–9 = número.
// Casilla i: fila = Math.floor(i / 9), columna = i % 9.

// ---------- Vecinos (misma fila, columna o cuadro) ----------

export const FILAS = [], COLUMNAS = [], CUADROS = [];
for (let k = 0; k < 9; k++) {
  FILAS.push([]); COLUMNAS.push([]); CUADROS.push([]);
}
for (let i = 0; i < 81; i++) {
  const f = Math.floor(i / 9), c = i % 9, b = Math.floor(f / 3) * 3 + Math.floor(c / 3);
  FILAS[f].push(i); COLUMNAS[c].push(i); CUADROS[b].push(i);
}
export const GRUPOS = [...FILAS, ...COLUMNAS, ...CUADROS];
export const VECINOS = [];
for (let i = 0; i < 81; i++) {
  const f = Math.floor(i / 9), c = i % 9, b = Math.floor(f / 3) * 3 + Math.floor(c / 3);
  VECINOS.push([...new Set([...FILAS[f], ...COLUMNAS[c], ...CUADROS[b]])].filter((j) => j !== i));
}
export const cuadroDe = (i) => Math.floor(Math.floor(i / 9) / 3) * 3 + Math.floor((i % 9) / 3);

const TODOS = 0x3fe; // bits 1..9
const bit = (v) => 1 << v;
const contarBits = (m) => { let n = 0; while (m) { m &= m - 1; n++; } return n; };
const valoresDe = (m) => { const r = []; for (let v = 1; v <= 9; v++) if (m & bit(v)) r.push(v); return r; };

// ---------- Reglas para el juego ----------

/** Números que caben en la casilla i según lo que ya hay en el tablero. */
export function candidatos(tablero, i) {
  if (tablero[i]) return [];
  let usado = 0;
  for (const j of VECINOS[i]) usado |= bit(tablero[j]);
  return valoresDe(TODOS & ~usado);
}

/** Casillas que chocan con otra igual en su fila, columna o cuadro. */
export function conflictos(tablero) {
  const malas = new Set();
  for (let i = 0; i < 81; i++) {
    if (!tablero[i]) continue;
    for (const j of VECINOS[i]) if (tablero[j] === tablero[i]) { malas.add(i); malas.add(j); }
  }
  return malas;
}

export const estaCompleto = (tablero, solucion) => tablero.every((v, i) => v === solucion[i]);

// ---------- Resolver por fuerza (para comprobar que hay una sola solución) ----------

/** Cuenta soluciones hasta `limite`. Devuelve { cantidad, solucion }. */
export function contarSoluciones(tablero, limite = 2) {
  const g = tablero.slice();
  let cantidad = 0, solucion = null;
  const filas = new Array(9).fill(0), cols = new Array(9).fill(0), cuads = new Array(9).fill(0);
  for (let i = 0; i < 81; i++) {
    const v = g[i];
    if (!v) continue;
    const f = Math.floor(i / 9), c = i % 9, b = cuadroDe(i);
    if ((filas[f] | cols[c] | cuads[b]) & bit(v)) return { cantidad: 0, solucion: null };
    filas[f] |= bit(v); cols[c] |= bit(v); cuads[b] |= bit(v);
  }
  const buscar = () => {
    // casilla vacía con menos opciones
    let mejor = -1, mejorMask = 0, mejorN = 10;
    for (let i = 0; i < 81; i++) {
      if (g[i]) continue;
      const m = TODOS & ~(filas[Math.floor(i / 9)] | cols[i % 9] | cuads[cuadroDe(i)]);
      const n = contarBits(m);
      if (n < mejorN) { mejor = i; mejorMask = m; mejorN = n; if (n <= 1) break; }
    }
    if (mejor === -1) { cantidad++; if (!solucion) solucion = g.slice(); return cantidad >= limite; }
    if (mejorN === 0) return false;
    const f = Math.floor(mejor / 9), c = mejor % 9, b = cuadroDe(mejor);
    for (const v of valoresDe(mejorMask)) {
      g[mejor] = v; filas[f] |= bit(v); cols[c] |= bit(v); cuads[b] |= bit(v);
      if (buscar()) return true;
      g[mejor] = 0; filas[f] &= ~bit(v); cols[c] &= ~bit(v); cuads[b] &= ~bit(v);
    }
    return false;
  };
  buscar();
  return { cantidad, solucion };
}

// ---------- Resolver como una persona (para calificar la dificultad y dar pistas) ----------

// Técnicas, de la más fácil a la más difícil:
//  1 = única opción en la casilla
//  2 = único lugar en la fila, columna o cuadro
//  3 = descartes por pares y por líneas del cuadro
// Si hace falta algo más, el tablero queda fuera (nivel 4).

function iniciarMarcas(tablero) {
  const marcas = new Array(81).fill(0);
  for (let i = 0; i < 81; i++) {
    if (tablero[i]) continue;
    let usado = 0;
    for (const j of VECINOS[i]) usado |= bit(tablero[j]);
    marcas[i] = TODOS & ~usado;
  }
  return marcas;
}

function poner(tablero, marcas, i, v) {
  tablero[i] = v; marcas[i] = 0;
  for (const j of VECINOS[i]) marcas[j] &= ~bit(v);
}

function buscarUnicaOpcion(tablero, marcas) {
  for (let i = 0; i < 81; i++) {
    if (!tablero[i] && contarBits(marcas[i]) === 1) return { casilla: i, valor: valoresDe(marcas[i])[0] };
  }
  return null;
}

function buscarUnicoLugar(tablero, marcas) {
  for (let g = 0; g < 27; g++) {
    for (let v = 1; v <= 9; v++) {
      let lugar = -1, n = 0;
      for (const i of GRUPOS[g]) {
        if (tablero[i] === v) { n = -1; break; }
        if (marcas[i] & bit(v)) { lugar = i; n++; }
      }
      if (n === 1) {
        const tipo = g < 9 ? 'fila' : g < 18 ? 'columna' : 'cuadro';
        return { casilla: lugar, valor: v, tipo };
      }
    }
  }
  return null;
}

function aplicarDescartes(tablero, marcas) {
  let cambio = false;
  // Pares desnudos: dos casillas de un grupo con los mismos dos números.
  for (const grupo of GRUPOS) {
    const pares = grupo.filter((i) => !tablero[i] && contarBits(marcas[i]) === 2);
    for (let a = 0; a < pares.length; a++) {
      for (let b = a + 1; b < pares.length; b++) {
        if (marcas[pares[a]] !== marcas[pares[b]]) continue;
        const m = marcas[pares[a]];
        for (const i of grupo) {
          if (i !== pares[a] && i !== pares[b] && !tablero[i] && (marcas[i] & m)) { marcas[i] &= ~m; cambio = true; }
        }
      }
    }
  }
  // Líneas dentro del cuadro (y al revés).
  for (let b = 0; b < 9; b++) {
    for (let v = 1; v <= 9; v++) {
      const lugares = CUADROS[b].filter((i) => !tablero[i] && (marcas[i] & bit(v)));
      if (lugares.length < 2) continue;
      const fs = new Set(lugares.map((i) => Math.floor(i / 9))), cs = new Set(lugares.map((i) => i % 9));
      const linea = fs.size === 1 ? FILAS[[...fs][0]] : cs.size === 1 ? COLUMNAS[[...cs][0]] : null;
      if (!linea) continue;
      for (const i of linea) {
        if (cuadroDe(i) !== b && !tablero[i] && (marcas[i] & bit(v))) { marcas[i] &= ~bit(v); cambio = true; }
      }
    }
  }
  for (const linea of [...FILAS, ...COLUMNAS]) {
    for (let v = 1; v <= 9; v++) {
      const lugares = linea.filter((i) => !tablero[i] && (marcas[i] & bit(v)));
      if (lugares.length < 2) continue;
      const bs = new Set(lugares.map(cuadroDe));
      if (bs.size !== 1) continue;
      const b = [...bs][0];
      for (const i of CUADROS[b]) {
        if (!linea.includes(i) && !tablero[i] && (marcas[i] & bit(v))) { marcas[i] &= ~bit(v); cambio = true; }
      }
    }
  }
  return cambio;
}

/** Califica un tablero: { nivel: 1|2|3|4, resuelto } (4 = necesita técnicas que no usamos). */
export function calificar(tablero) {
  const g = tablero.slice();
  const marcas = iniciarMarcas(g);
  let nivel = 0;
  while (g.includes(0)) {
    let paso = buscarUnicaOpcion(g, marcas);
    if (paso) { poner(g, marcas, paso.casilla, paso.valor); nivel = Math.max(nivel, 1); continue; }
    paso = buscarUnicoLugar(g, marcas);
    if (paso) { poner(g, marcas, paso.casilla, paso.valor); nivel = Math.max(nivel, 2); continue; }
    if (aplicarDescartes(g, marcas)) { nivel = Math.max(nivel, 3); continue; }
    return { nivel: 4, resuelto: false };
  }
  return { nivel: Math.max(nivel, 1), resuelto: true };
}

/**
 * Pista para quien juega. Mira el tablero actual y la solución:
 *  - si hay un número equivocado, lo señala;
 *  - si no, busca la casilla más fácil de deducir y explica por qué;
 *  - si no encuentra una deducción sencilla, muestra un número de la solución.
 * Devuelve { casilla, valor, tipo, texto }.
 */
export function pista(tablero, solucion) {
  for (let i = 0; i < 81; i++) {
    if (tablero[i] && tablero[i] !== solucion[i]) {
      return { casilla: i, valor: solucion[i], tipo: 'error', texto: `El ${tablero[i]} no va en esta casilla.` };
    }
  }
  const marcas = iniciarMarcas(tablero);
  let paso = buscarUnicaOpcion(tablero, marcas);
  if (paso) return { ...paso, tipo: 'unica', texto: `Aquí solo cabe el ${paso.valor}: los demás números ya están en su fila, su columna o su cuadro.` };
  paso = buscarUnicoLugar(tablero, marcas);
  if (paso) {
    const donde = { fila: 'esta fila', columna: 'esta columna', cuadro: 'este cuadro' }[paso.tipo];
    return { casilla: paso.casilla, valor: paso.valor, tipo: 'lugar', texto: `En ${donde}, el ${paso.valor} solo puede ir aquí.` };
  }
  const vacia = tablero.findIndex((v) => !v);
  if (vacia === -1) return null;
  // la vacía con menos opciones, para que la ayuda sirva más
  let mejor = vacia, menos = 10;
  for (let i = 0; i < 81; i++) {
    if (tablero[i]) continue;
    const n = contarBits(marcas[i]);
    if (n < menos) { menos = n; mejor = i; }
  }
  return { casilla: mejor, valor: solucion[mejor], tipo: 'regalo', texto: `Esta es difícil. Te regalo el ${solucion[mejor]} para que sigas.` };
}

// ---------- Generar tableros (lo usa herramientas/generar_niveles.js) ----------

export function generarCompleto(azar) {
  const g = new Array(81).fill(0);
  const llenar = (i) => {
    if (i === 81) return true;
    for (const v of azar.barajar([1, 2, 3, 4, 5, 6, 7, 8, 9])) {
      if (VECINOS[i].every((j) => g[j] !== v)) {
        g[i] = v;
        if (llenar(i + 1)) return true;
        g[i] = 0;
      }
    }
    return false;
  };
  llenar(0);
  return g;
}

export const DIFICULTADES = {
  facil: { nivel: 1, fijosMin: 38, fijosMax: 44 },
  medio: { nivel: 2, fijosMin: 30, fijosMax: 35 },
  dificil: { nivel: 3, fijosMin: 25, fijosMax: 31 },
};

/** Intenta generar un tablero de la dificultad pedida. Devuelve null si este intento no sirvió. */
export function intentarGenerar(azar, dificultad) {
  const meta = DIFICULTADES[dificultad];
  const solucion = generarCompleto(azar);
  const tablero = solucion.slice();
  const objetivo = meta.fijosMin + azar.entero(meta.fijosMax - meta.fijosMin + 1);
  let fijos = 81;
  // se quitan casillas en parejas simétricas (se ve más ordenado)
  for (const i of azar.barajar([...Array(41).keys()])) {
    if (fijos <= objetivo) break;
    const j = 80 - i;
    const guardaI = tablero[i], guardaJ = tablero[j];
    tablero[i] = 0; tablero[j] = 0;
    if (contarSoluciones(tablero, 2).cantidad !== 1) { tablero[i] = guardaI; tablero[j] = guardaJ; continue; }
    fijos -= i === j ? 1 : 2;
  }
  if (fijos > meta.fijosMax) return null;
  const { nivel } = calificar(tablero);
  if (nivel !== meta.nivel) return null;
  return { tablero, solucion, fijos, dificultad };
}

export const aTexto = (t) => t.join('');
export const deTexto = (s) => [...s].map(Number);

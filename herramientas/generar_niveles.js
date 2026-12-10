// Genera los niveles base del prototipo y los deja en app/datos/.
// Uso (desde la carpeta Ratico):  node herramientas/generar_niveles.js
// Siempre da los mismos niveles (azar con semilla, en app/js/logica/semilla.js).
// Del nivel siguiente en adelante la app crea los niveles sola (app/js/logica/niveles.js),
// con la misma semilla: el nivel 31 es el que este generador daría si siguiera.

import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { crearAzar } from '../app/js/logica/azar.js';
import { semilla } from '../app/js/logica/semilla.js';
import { temaDeSopa } from '../app/js/logica/niveles.js';
import * as sudoku from '../app/js/logica/sudoku.js';
import * as solitario from '../app/js/logica/solitario.js';
import * as sopa from '../app/js/logica/sopa.js';

const aqui = dirname(fileURLToPath(import.meta.url));
const DATOS = join(aqui, '..', 'app', 'datos');
mkdirSync(DATOS, { recursive: true });

const guardar = (nombre, datos) => {
  writeFileSync(join(DATOS, nombre), JSON.stringify(datos));
  console.log(`  ${nombre}: ${(JSON.stringify(datos).length / 1024).toFixed(0)} KB`);
};

// ---------- Sudoku: 30 por dificultad ----------
console.log('Sudoku…');
const SUDOKU_POR_DIF = 30;
const sud = {};
for (const dif of Object.keys(sudoku.DIFICULTADES)) {
  sud[dif] = [];
  let intentos = 0;
  for (let n = 1; n <= SUDOKU_POR_DIF; n++) {
    let r = null;
    for (let k = 0; !r; k++) { intentos++; r = sudoku.intentarGenerar(crearAzar(semilla('sudoku', dif, n, k)), dif); }
    sud[dif].push({ nivel: n, tablero: sudoku.aTexto(r.tablero), solucion: sudoku.aTexto(r.solucion), fijos: r.fijos });
  }
  console.log(`  ${dif}: ${SUDOKU_POR_DIF} tableros (${intentos} intentos)`);
}
guardar('sudoku.json', sud);

// ---------- Solitario de fichas: 30 niveles que van subiendo ----------
console.log('Solitario de fichas…');
const sol = [];
for (let n = 1; n <= solitario.NIVELES_BASE; n++) {
  sol.push(solitario.generarNivel(crearAzar(semilla('solitario', n)), solitario.configuracion(n)));
}
console.log(`  ${sol.length} niveles, de ${sol[0].fichas.length} a ${sol.at(-1).fichas.length} fichas`);
guardar('solitario.json', sol);

// ---------- Sopa de letras: 20 por dificultad, rotando temas ----------
// Las sopas base usan solo las palabras de sopa.TEMAS (no las de MAS_PALABRAS), para que no cambien.
console.log('Sopa de letras…');
const sp = {};
for (const dif of Object.keys(sopa.TAMANOS)) {
  sp[dif] = [];
  for (let n = 1; n <= 20; n++) {
    const tema = temaDeSopa(dif, n);
    let r = null;
    for (let k = 0; !r; k++) r = sopa.intentarGenerar(crearAzar(semilla('sopa', dif, n, k)), { tema, dificultad: dif });
    sp[dif].push({ nivel: n, ...r });
  }
  console.log(`  ${dif}: 20 sopas`);
}
guardar('sopa.json', sp);

// catálogo de fichas para la pantalla
guardar('fichas.json', solitario.CATALOGO);
console.log('Listo.');

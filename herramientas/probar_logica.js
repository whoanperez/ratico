// Pruebas del motor de Ratico (sin pantalla).
// Uso (desde la carpeta Ratico):  node herramientas/probar_logica.js

import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import * as sudoku from '../app/js/logica/sudoku.js';
import * as solitario from '../app/js/logica/solitario.js';
import * as sopa from '../app/js/logica/sopa.js';
import { crearProgreso, enPalabras } from '../app/js/logica/progreso.js';
import { crearNiveles, crearSudoku, crearSolitario, crearSopa, temaDeSopa } from '../app/js/logica/niveles.js';

const DATOS = join(dirname(fileURLToPath(import.meta.url)), '..', 'app', 'datos');
const leer = (n) => JSON.parse(readFileSync(join(DATOS, n), 'utf8'));
let fallas = 0, pruebas = 0;
const ok = (cond, msg) => { pruebas++; if (!cond) { fallas++; console.log('  FALLA:', msg); } };

// ---------- Sudoku ----------
console.log('Sudoku');
const sud = leer('sudoku.json');
const nivelEsperado = { facil: 1, medio: 2, dificil: 3 };
for (const dif in sud) {
  for (const s of sud[dif]) {
    const t = sudoku.deTexto(s.tablero), sol = sudoku.deTexto(s.solucion);
    const r = sudoku.contarSoluciones(t, 2);
    ok(r.cantidad === 1, `${dif} ${s.nivel}: tiene ${r.cantidad} soluciones`);
    ok(sudoku.aTexto(r.solucion) === s.solucion, `${dif} ${s.nivel}: la solución guardada no coincide`);
    ok(sudoku.calificar(t).nivel === nivelEsperado[dif], `${dif} ${s.nivel}: dificultad distinta`);
    ok(sudoku.conflictos(sol).size === 0, `${dif} ${s.nivel}: la solución tiene choques`);
    ok(t.every((v, i) => !v || v === sol[i]), `${dif} ${s.nivel}: un número fijo no está en la solución`);
    const p = sudoku.pista(t, sol);
    ok(p && p.valor === sol[p.casilla] && !t[p.casilla], `${dif} ${s.nivel}: la pista no sirve`);
  }
  const fijos = sud[dif].map((s) => s.fijos);
  console.log(`  ${dif}: ${sud[dif].length} tableros, entre ${Math.min(...fijos)} y ${Math.max(...fijos)} números dados`);
}
// pista con un error
{
  const s = sud.facil[0], t = sudoku.deTexto(s.tablero), sol = sudoku.deTexto(s.solucion);
  const i = t.findIndex((v) => !v);
  t[i] = sol[i] === 9 ? 1 : sol[i] + 1;
  ok(sudoku.pista(t, sol).tipo === 'error', 'la pista no señala el número equivocado');
  ok(sudoku.conflictos([5, 5, ...new Array(79).fill(0)]).size === 2, 'conflictos no ve dos cincos en la fila');
  ok(JSON.stringify(sudoku.candidatos(sudoku.deTexto(s.solucion).map((v, k) => (k === 0 ? 0 : v)), 0)) === `[${sol[0]}]`, 'candidatos falla');
}
// jugar un difícil completo solo con pistas
{
  const s = sud.dificil[0], t = sudoku.deTexto(s.tablero), sol = sudoku.deTexto(s.solucion);
  let pasos = 0, regalos = 0;
  while (t.includes(0) && pasos < 81) { const p = sudoku.pista(t, sol); if (p.tipo === 'regalo') regalos++; t[p.casilla] = p.valor; pasos++; }
  ok(sudoku.estaCompleto(t, sol), 'no se pudo terminar un difícil siguiendo pistas');
  console.log(`  difícil 1 terminado con ${pasos} pistas (${regalos} regaladas)`);
}

// ---------- Solitario de fichas ----------
console.log('Solitario de fichas');
const sol = leer('solitario.json');
for (const nv of sol) {
  const ids = new Set(nv.fichas.map((f) => f.id));
  ok(ids.size === nv.fichas.length, `nivel ${nv.nivel}: ids repetidos`);
  const cuenta = {};
  for (const f of nv.fichas) cuenta[f.tipo] = (cuenta[f.tipo] || 0) + 1;
  ok(Object.values(cuenta).every((c) => c % nv.iguales === 0), `nivel ${nv.nivel}: un dibujo no completa grupos`);
  ok(nv.fichas.every((f) => f.x >= 0 && f.y >= 0 && f.x + 2 <= nv.ancho && f.y + 2 <= nv.alto), `nivel ${nv.nivel}: ficha fuera del tablero`);
  // jugar la solución guardada
  let p = solitario.crearPartida(nv), maxBandeja = 0, eventos = [];
  for (const id of nv.solucion) {
    const r = solitario.tocar(p, id);
    eventos.push(r.evento); p = r.partida; maxBandeja = Math.max(maxBandeja, p.enBandeja.length);
  }
  ok(p.estado === 'ganada', `nivel ${nv.nivel}: la solución no gana (${p.estado})`);
  ok(!eventos.includes('no-libre'), `nivel ${nv.nivel}: la solución toca una ficha tapada`);
  // jugar siguiendo solo las pistas
  let q = solitario.crearPartida(nv), toques = 0;
  while (q.estado === 'jugando' && toques < 500) { const pi = solitario.pista(q); if (!pi) break; q = solitario.tocar(q, pi.id).partida; toques++; }
  if (q.estado !== 'ganada') console.log(`  aviso: nivel ${nv.nivel} siguiendo solo pistas terminó ${q.estado} con ${solitario.quedan(q)} fichas`);
}
{
  const nv = sol[5];
  const p = solitario.crearPartida(nv);
  const tapada = p.fichas.find((f) => !solitario.estaLibre(p.fichas, f));
  if (tapada) ok(solitario.tocar(p, tapada.id).evento === 'no-libre', 'se pudo tocar una ficha tapada');
  // se traba: llenar la bandeja con dibujos distintos
  let q = solitario.crearPartida({ nivel: 0, bandeja: 4, iguales: 2, ancho: 8, alto: 2, fichas: ['a', 'b', 'c', 'd', 'a', 'b', 'c', 'd'].map((t, k) => ({ id: `t${k}`, x: k * 2, y: 0, z: 0, tipo: t })) });
  for (const id of ['t0', 't1', 't2']) q = solitario.tocar(q, id).partida;
  ok(solitario.sinSalida(q) === false, 'sinSalida avisa antes de tiempo (todavía hay pareja libre)');
  const r = solitario.tocar(q, 't3');
  ok(r.evento === 'trabada' && r.partida.estado === 'trabada', 'no detecta la bandeja llena');
  const j = solitario.tocar(q, 't4');
  ok(j.evento === 'junto' && j.partida.enBandeja.length === 2, 'no junta la pareja');
}
console.log(`  ${sol.length} niveles, de ${sol[0].fichas.length} a ${sol.at(-1).fichas.length} fichas; todos se pueden terminar`);

// ---------- Sopa de letras ----------
console.log('Sopa de letras');
ok(sopa.normalizar('Piña') === 'PIÑA', 'normalizar quita la Ñ');
ok(sopa.normalizar('Maracuyá') === 'MARACUYA', 'normalizar no quita la tilde');
ok(sopa.normalizar('Águila') === 'AGUILA', 'normalizar con mayúscula tildada');
ok(sopa.linea([0, 0], [2, 3]) === null, 'linea acepta una línea torcida');
const sp = leer('sopa.json');
for (const dif in sp) {
  for (const s of sp[dif]) {
    ok(s.filas.length === s.lado && s.filas.every((f) => [...f].length === s.lado), `${dif} ${s.nivel}: cuadrícula mal formada`);
    ok(s.filas.every((f) => /^[A-ZÑ]+$/.test(f)), `${dif} ${s.nivel}: letra rara`);
    const halladas = new Set();
    for (const p of s.palabras) {
      const leida = p.celdas.map(([f, c]) => [...s.filas[f]][c]).join('');
      ok(leida === p.palabra, `${dif} ${s.nivel}: «${p.palabra}» se lee «${leida}»`);
      const ida = sopa.comprobar(s, p.celdas[0], p.celdas.at(-1), halladas);
      ok(ida && ida.palabra === p.palabra, `${dif} ${s.nivel}: no reconoce «${p.palabra}»`);
      const vuelta = sopa.comprobar(s, p.celdas.at(-1), p.celdas[0], halladas);
      ok(vuelta && vuelta.palabra === p.palabra, `${dif} ${s.nivel}: no reconoce «${p.palabra}» tocada al revés`);
      halladas.add(p.palabra);
      ok(sopa.comprobar(s, p.celdas[0], p.celdas.at(-1), halladas) === null, `${dif} ${s.nivel}: cuenta dos veces «${p.palabra}»`);
    }
    ok(sopa.pista(s, halladas) === null, `${dif} ${s.nivel}: pista cuando ya no falta nada`);
  }
  console.log(`  ${dif}: ${sp[dif].length} sopas de ${sp[dif][0].lado}×${sp[dif][0].lado} con ${sp[dif][0].palabras.length} palabras`);
}

// ---------- Niveles sin fin (los que la app crea sola después de los niveles base) ----------
console.log('Niveles sin fin');
{
  const niveles = crearNiveles(async (nombre) => leer(`${nombre}.json`));
  // los niveles base salen tal cual de datos/
  ok(await niveles.base('sudoku', 'facil') === 30 && await niveles.base('solitario', 'todos') === 30 && await niveles.base('sopa', 'dificil') === 20, 'cuenta mal los niveles base');
  const igual = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  ok(igual(await niveles.nivel('sudoku', 'medio', 7), sud.medio[6]), 'el sudoku base 7 no sale de datos/');
  ok(igual(await niveles.nivel('solitario', 'todos', 30), sol[29]), 'el tablero base 30 no sale de datos/');
  ok(igual(await niveles.nivel('sopa', 'facil', 20), sp.facil[19]), 'la sopa base 20 no sale de datos/');
  // el tema de cada sopa base es el que da temaDeSopa (así la 21 sigue a la 20)
  for (const dif in sp) for (const s of sp[dif]) ok(temaDeSopa(dif, s.nivel) === s.tema, `${dif} ${s.nivel}: el tema no sigue la rotación`);
  // las palabras de más cumplen las reglas
  for (const [tema, lista] of Object.entries(sopa.MAS_PALABRAS)) {
    ok(tema in sopa.TEMAS, `MAS_PALABRAS tiene un tema que no existe: ${tema}`);
    const todas = sopa.palabrasDe(tema).map(sopa.normalizar);
    ok(new Set(todas).size === todas.length, `${tema}: hay palabras repetidas`);
    for (const p of lista) ok(/^\p{L}+$/u.test(p) && sopa.normalizar(p).length <= 10, `${tema}: «${p}» no cumple las reglas`);
  }

  // sudokus nuevos: una sola solución, la dificultad pedida, siempre el mismo con el mismo número
  for (const dif of Object.keys(sudoku.DIFICULTADES)) {
    const vistos = new Set(sud[dif].map((s) => s.tablero));
    for (let n = 31; n <= 50; n++) {
      const s = await niveles.nivel('sudoku', dif, n);
      const t = sudoku.deTexto(s.tablero), sol2 = sudoku.deTexto(s.solucion);
      const r = sudoku.contarSoluciones(t, 2);
      ok(s.nivel === n && s.nuevo === true, `sudoku ${dif} ${n}: número o marca de nuevo mal`);
      ok(r.cantidad === 1 && sudoku.aTexto(r.solucion) === s.solucion, `sudoku ${dif} ${n}: no tiene una sola solución`);
      ok(sudoku.calificar(t).nivel === nivelEsperado[dif], `sudoku ${dif} ${n}: dificultad distinta`);
      ok(t.every((v, i) => !v || v === sol2[i]), `sudoku ${dif} ${n}: un número fijo no está en la solución`);
      ok(!vistos.has(s.tablero), `sudoku ${dif} ${n}: repite un tablero anterior`);
      vistos.add(s.tablero);
    }
    ok(crearSudoku(dif, 77).tablero === crearSudoku(dif, 77).tablero, `sudoku ${dif}: el 77 no sale igual dos veces`);
  }
  ok(await niveles.nivel('sudoku', 'facil', 40) === await niveles.nivel('sudoku', 'facil', 40), 'no guarda el nivel ya creado');
  console.log('  sudoku: del 31 al 50 en las tres dificultades, una sola solución y la dificultad pedida');

  // tableros de fichas nuevos: siempre tienen salida y no se vuelven imposibles
  const fichasNuevas = [];
  for (let n = 31; n <= 70; n++) {
    const nv = await niveles.nivel('solitario', 'todos', n);
    fichasNuevas.push(nv.fichas.length);
    ok(nv.nivel === n && nv.nuevo === true, `fichas ${n}: número o marca de nuevo mal`);
    const cuenta = {};
    for (const f of nv.fichas) cuenta[f.tipo] = (cuenta[f.tipo] || 0) + 1;
    ok(Object.values(cuenta).every((c) => c % nv.iguales === 0), `fichas ${n}: un dibujo no completa grupos`);
    let p = solitario.crearPartida(nv);
    for (const id of nv.solucion) p = solitario.tocar(p, id).partida;
    ok(p.estado === 'ganada', `fichas ${n}: la solución no gana (${p.estado})`);
    ok(nv.bandeja >= 4 && nv.bandeja <= 5, `fichas ${n}: bandeja de ${nv.bandeja}`);
  }
  ok(Math.max(...fichasNuevas) <= sol[29].fichas.length + 6, 'los tableros nuevos crecen más allá del nivel 30');
  ok(crearSolitario(99).fichas.map((f) => f.tipo).join() === crearSolitario(99).fichas.map((f) => f.tipo).join(), 'el tablero 99 no sale igual dos veces');
  console.log(`  fichas: del 31 al 70 todos se pueden terminar, de ${Math.min(...fichasNuevas)} a ${Math.max(...fichasNuevas)} fichas`);

  // sopas nuevas: bien formadas, cada palabra una sola vez, y variadas
  for (const dif of Object.keys(sopa.TAMANOS)) {
    const juegos = new Set();
    for (let n = 21; n <= 80; n++) {
      const s = await niveles.nivel('sopa', dif, n);
      ok(s.nivel === n && s.nuevo === true && s.tema === temaDeSopa(dif, n), `sopa ${dif} ${n}: número, tema o marca de nuevo mal`);
      ok(s.filas.length === s.lado && s.filas.every((f) => /^[A-ZÑ]+$/.test(f) && [...f].length === s.lado), `sopa ${dif} ${n}: cuadrícula mal formada`);
      ok(s.palabras.length === sopa.TAMANOS[dif].palabras, `sopa ${dif} ${n}: cantidad de palabras`);
      const permitidas = new Set(sopa.palabrasDe(s.tema).map(sopa.normalizar));
      const halladas = new Set();
      for (const p of s.palabras) {
        ok(permitidas.has(p.palabra), `sopa ${dif} ${n}: «${p.palabra}» no es del tema`);
        const leida = p.celdas.map(([f, c]) => [...s.filas[f]][c]).join('');
        ok(leida === p.palabra, `sopa ${dif} ${n}: «${p.palabra}» se lee «${leida}»`);
        const ida = sopa.comprobar(s, p.celdas[0], p.celdas.at(-1), halladas);
        ok(ida && ida.palabra === p.palabra, `sopa ${dif} ${n}: no reconoce «${p.palabra}»`);
        halladas.add(p.palabra);
      }
      juegos.add(s.palabras.map((p) => p.palabra).sort().join());
    }
    ok(juegos.size >= 55, `sopa ${dif}: poca variedad (${juegos.size} juegos de palabras distintos en 60 sopas)`);
    console.log(`  sopa ${dif}: del 21 al 80, ${juegos.size} juegos de palabras distintos en 60 sopas`);
  }
  ok(crearSopa('dificil', 123).filas.join() === crearSopa('dificil', 123).filas.join(), 'la sopa 123 no sale igual dos veces');
  let fallo = null;
  try { await niveles.nivel('sudoku', 'facil', 0); } catch (e) { fallo = e; }
  ok(fallo, 'acepta el nivel 0');
}

// ---------- Progreso ----------
console.log('Progreso');
{
  const mem = { d: {}, getItem(k) { return this.d[k] ?? null; }, setItem(k, v) { this.d[k] = v; } };
  const pr = crearProgreso(mem);
  const dia = (n) => new Date(2026, 10, n, 10);
  const r1 = pr.registrar('sudoku', 'facil', 1, { segundos: 300, pistas: 0 }, dia(10));
  ok(r1.sellosNuevos.some((s) => s.id === 'primero') && r1.sellosNuevos.some((s) => s.id === 'sin-pistas'), 'sellos del primer nivel');
  const r2 = pr.registrar('sudoku', 'facil', 2, { segundos: 200, pistas: 1 }, dia(11));
  ok(r2.mensaje.includes('rápido'), `no compara con el promedio propio: ${r2.mensaje}`);
  const r3 = pr.registrar('sopa', 'facil', 1, { segundos: 100 }, dia(12));
  ok(r3.racha === 3 && r3.sellosNuevos.some((s) => s.id === 'racha-3'), 'racha de tres días');
  const r4 = pr.registrar('solitario', 'todos', 1, { segundos: 100 }, dia(12));
  ok(r4.sellosNuevos.some((s) => s.id === 'los-tres') && !r4.sellosNuevos.some((s) => s.id === 'racha-3'), 'los tres juegos (y el sello de racha no se repite)');
  ok(pr.racha(dia(13)) === 3, 'la racha se pierde antes de que pase el día');
  ok(pr.racha(dia(14)) === 0, 'la racha no se reinicia');
  ok(pr.siguiente('sudoku', 'facil', 30) === 3, 'siguiente nivel');
  const pr2 = crearProgreso(mem);
  ok(pr2.totalHechos() === 4, 'no se guardó en el almacén');
  const roto = crearProgreso({ getItem() { throw new Error('x'); }, setItem() { throw new Error('x'); } });
  ok(roto.registrar('sopa', 'facil', 1, { segundos: 60 }).mensaje, 'sin almacenamiento se cae');
  ok(enPalabras(80) === '1 minuto y 20 segundos' && enPalabras(45) === '45 segundos' && enPalabras(720) === '12 minutos', 'tiempos en palabras');
}

console.log(`\n${pruebas - fallas} de ${pruebas} pruebas bien${fallas ? `, ${fallas} fallas` : ''}.`);
process.exit(fallas ? 1 : 0);

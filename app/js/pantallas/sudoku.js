// Pantalla del sudoku: tablero 9×9, teclado propio, lápiz, borrar, deshacer sin límite y pista.

import { conflictos, estaCompleto, pista as pedirPista, deTexto, VECINOS, cuadroDe } from '../logica/sudoku.js';
import { h, boton, barra, crearReloj, medirZona, NOMBRE_DIFICULTAD } from '../util.js';
import { sonido } from '../sonido.js';

export async function pantallaSudoku(ctx, dificultad, nivel) {
  // Hecho o nuevo: los primeros vienen en datos/ y, del siguiente en adelante, los crea el motor. No hay último.
  if (!Number.isSafeInteger(nivel)) return null;
  const dato = await ctx.nivel('sudoku', dificultad, nivel);
  if (!dato) return null;

  const inicial = deTexto(dato.tablero), solucion = deTexto(dato.solucion);
  const fijo = inicial.map((v) => v !== 0);

  // estado de la partida
  let tablero = inicial.slice();
  let notas = new Array(81).fill(0); // números a lápiz, como bits
  let historial = []; // cada jugada: lista de [casilla, número anterior, notas anteriores]
  let pistas = 0;
  let segundosPrevios = 0;

  const guardado = ctx.progreso.enCurso('sudoku');
  if (guardado && guardado.dificultad === dificultad && guardado.nivel === nivel && guardado.tablero) {
    tablero = deTexto(guardado.tablero);
    notas = guardado.notas.slice();
    historial = guardado.historial || [];
    pistas = guardado.pistas || 0;
    segundosPrevios = guardado.segundos || 0;
  }
  const reloj = crearReloj(segundosPrevios);

  let elegida = -1, lapiz = false, pistaEn = -1, mensaje = '', terminado = false;

  const guardar = () => {
    if (terminado || !historial.length) return;
    ctx.progreso.guardarEnCurso('sudoku', {
      dificultad, nivel, tablero: tablero.join(''), notas, historial, pistas,
      segundos: Math.round(reloj.segundos()), cuando: Date.now(),
    });
  };

  // ---------- armar la pantalla ----------

  const casillas = [];
  const cuadros = Array.from({ length: 9 }, () => h('div', { class: 'su-cuadro' }));
  for (let i = 0; i < 81; i++) {
    const c = h('button', { type: 'button', class: 'su-casilla', 'data-casilla': i, onclick: () => elegir(i) });
    casillas.push(c);
    cuadros[cuadroDe(i)].append(c);
  }
  const elTablero = h('div', { class: 'su-tablero', role: 'group', 'aria-label': 'Tablero de sudoku' }, cuadros);

  const aviso = h('p', { class: 'aviso', role: 'status', 'aria-live': 'polite' });

  const teclas = [];
  for (let v = 1; v <= 9; v++) {
    const t = h('button', { type: 'button', class: 'tecla', 'data-num': v, 'aria-label': `Número ${v}`, onclick: () => poner(v) }, String(v));
    teclas.push(t);
  }
  const teclaBorrar = boton('Borrar', { icono: 'borrar', clase: 'tecla tecla-borrar', 'data-accion': 'borrar', onclick: borrar });

  const btnDeshacer = boton('Deshacer', { icono: 'deshacer', 'data-accion': 'deshacer', onclick: deshacer });
  const btnLapiz = boton('Lápiz', { icono: 'lapiz', clase: 'boton-lapiz', 'data-accion': 'lapiz', 'aria-pressed': 'false', onclick: cambiarLapiz });
  const btnPista = boton('Pista', { icono: 'pista', 'data-accion': 'pista', onclick: darPista });

  const nodo = h('div', { class: 'juego juego-sudoku' },
    barra(ctx, { titulo: `Sudoku ${NOMBRE_DIFICULTAD[dificultad].toLowerCase()}`, sub: `Nivel ${nivel}` }),
    medirZona(h('div', { class: 'zona' }, elTablero)),
    aviso,
    h('div', { class: 'teclado', role: 'group', 'aria-label': 'Números' }, teclas, teclaBorrar),
    h('div', { class: 'acciones acciones-3' }, btnDeshacer, btnLapiz, btnPista),
  );

  // ---------- pintar ----------

  function pintar() {
    const malas = conflictos(tablero);
    const valorElegido = elegida >= 0 ? tablero[elegida] : 0;
    const vecinas = elegida >= 0 ? new Set(VECINOS[elegida]) : new Set();
    const cuenta = new Array(10).fill(0);

    for (let i = 0; i < 81; i++) {
      const c = casillas[i], v = tablero[i];
      if (v) cuenta[v]++;
      const clases = ['su-casilla'];
      if (fijo[i]) clases.push('fija');
      if (i === elegida) clases.push('elegida');
      else if (valorElegido && v === valorElegido) clases.push('igual');
      else if (vecinas.has(i)) clases.push('vecina');
      if (malas.has(i)) clases.push('choca');
      if (i === pistaEn) clases.push('con-pista');
      c.className = clases.join(' ');

      const f = Math.floor(i / 9) + 1, col = (i % 9) + 1;
      if (v) {
        c.replaceChildren(h('span', { class: 'su-num' }, String(v)));
        c.setAttribute('aria-label', `Fila ${f}, columna ${col}: ${v}${fijo[i] ? ', del tablero' : ''}${malas.has(i) ? ', se repite' : ''}`);
      } else if (notas[i]) {
        const marcas = [];
        for (let n = 1; n <= 9; n++) marcas.push(h('span', {}, notas[i] & (1 << n) ? String(n) : ''));
        c.replaceChildren(h('span', { class: 'su-notas' }, marcas));
        c.setAttribute('aria-label', `Fila ${f}, columna ${col}: vacía, con anotaciones`);
      } else {
        c.replaceChildren();
        c.setAttribute('aria-label', `Fila ${f}, columna ${col}: vacía`);
      }
    }
    teclas.forEach((t, k) => t.classList.toggle('completo', cuenta[k + 1] >= 9));
    btnLapiz.setAttribute('aria-pressed', String(lapiz));
    btnLapiz.querySelector('.boton-texto').textContent = lapiz ? 'Lápiz: sí' : 'Lápiz: no';
    nodo.classList.toggle('con-lapiz', lapiz);
    btnDeshacer.classList.toggle('sin-uso', !historial.length);

    let texto = mensaje;
    if (!texto) {
      if (elegida < 0) texto = 'Toca una casilla y después un número.';
      else if (lapiz) texto = 'Con el lápiz anotas números posibles, en pequeño.';
    }
    aviso.textContent = texto;
  }

  // ---------- jugadas ----------

  function elegir(i) {
    elegida = i; pistaEn = -1; mensaje = '';
    sonido.toque();
    pintar();
  }

  function aplicar(cambios) {
    historial.push(cambios);
    reloj.marcar();
    guardar();
  }

  function poner(v) {
    if (terminado) return;
    pistaEn = -1;
    if (elegida < 0) { mensaje = 'Primero toca la casilla donde va el número.'; sonido.no(); return pintar(); }
    if (fijo[elegida]) { mensaje = 'Ese número viene con el tablero y no se cambia.'; sonido.no(); return pintar(); }
    const i = elegida, cambios = [];
    const anotar = (j) => cambios.push([j, tablero[j], notas[j]]);
    mensaje = '';
    if (lapiz) {
      if (tablero[i]) { mensaje = 'Esta casilla ya tiene número. Si quieres anotar, primero bórralo.'; return pintar(); }
      anotar(i);
      notas[i] ^= 1 << v;
      sonido.toque();
    } else {
      if (tablero[i] === v) return;
      anotar(i);
      tablero[i] = v; notas[i] = 0;
      // el número recién puesto se quita de las anotaciones de su fila, columna y cuadro
      for (const j of VECINOS[i]) if (!tablero[j] && (notas[j] & (1 << v))) { anotar(j); notas[j] &= ~(1 << v); }
      sonido.poner();
    }
    aplicar(cambios);
    despuesDePoner(i, v);
  }

  function despuesDePoner(i, v) {
    if (estaCompleto(tablero, solucion)) return terminar();
    if (!lapiz && conflictos(tablero).has(i)) {
      mensaje = `Ya hay otro ${v} en la misma fila, columna o cuadro. Puedes cambiarlo cuando quieras.`;
    } else if (!tablero.includes(0)) {
      mensaje = 'El tablero está lleno, pero algún número no cuadra. Toca «Pista» y te muestro cuál.';
    }
    pintar();
  }

  function borrar() {
    if (terminado) return;
    pistaEn = -1; mensaje = '';
    if (elegida < 0) { mensaje = 'Primero toca la casilla que quieres borrar.'; return pintar(); }
    if (fijo[elegida]) { mensaje = 'Ese número viene con el tablero y no se borra.'; sonido.no(); return pintar(); }
    if (!tablero[elegida] && !notas[elegida]) return pintar();
    const cambios = [[elegida, tablero[elegida], notas[elegida]]];
    tablero[elegida] = 0; notas[elegida] = 0;
    sonido.toque();
    aplicar(cambios);
    pintar();
  }

  function deshacer() {
    if (terminado) return;
    pistaEn = -1;
    const cambios = historial.pop();
    if (!cambios) { mensaje = 'No hay nada que deshacer.'; return pintar(); }
    for (let k = cambios.length - 1; k >= 0; k--) {
      const [j, v, n] = cambios[k];
      tablero[j] = v; notas[j] = n;
    }
    elegida = cambios[0][0];
    mensaje = 'Listo, se deshizo la última jugada.';
    sonido.toque();
    reloj.marcar();
    if (historial.length) guardar(); else ctx.progreso.borrarEnCurso('sudoku');
    pintar();
  }

  function cambiarLapiz() {
    lapiz = !lapiz; mensaje = ''; pistaEn = -1;
    sonido.toque();
    pintar();
  }

  function darPista() {
    if (terminado) return;
    const p = pedirPista(tablero, solucion);
    if (!p) return;
    pistas++;
    elegida = p.casilla; pistaEn = p.casilla; mensaje = p.texto;
    sonido.acierto();
    if (p.tipo === 'regalo') {
      const i = p.casilla, cambios = [[i, tablero[i], notas[i]]];
      tablero[i] = p.valor; notas[i] = 0;
      for (const j of VECINOS[i]) if (!tablero[j] && (notas[j] & (1 << p.valor))) { cambios.push([j, tablero[j], notas[j]]); notas[j] &= ~(1 << p.valor); }
      aplicar(cambios);
      if (estaCompleto(tablero, solucion)) return terminar();
    } else {
      reloj.marcar();
      if (historial.length) guardar();
    }
    pintar();
  }

  function terminar() {
    terminado = true;
    pintar();
    const resultado = ctx.progreso.registrar('sudoku', dificultad, nivel, { segundos: Math.max(1, reloj.segundos()), pistas });
    ctx.terminar({ juego: 'sudoku', dificultad, nivel, resultado });
  }

  pintar();
  return { nodo, salir: guardar, alVolver: () => reloj.retomar() };
}

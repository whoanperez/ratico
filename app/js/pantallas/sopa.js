// Pantalla de la sopa de letras: se toca la primera letra y luego la última (sin arrastrar).

import { comprobar, pista as pedirPista } from '../logica/sopa.js';
import { h, boton, barra, icono, crearReloj, NOMBRE_DIFICULTAD } from '../util.js';
import { sonido } from '../sonido.js';

const RESALTADORES = 5; // colores de resaltador que se van turnando

export async function pantallaSopa(ctx, dificultad, nivel) {
  // Hecha o nueva: las primeras vienen en datos/ y, de la siguiente en adelante, las crea el motor. No hay última.
  if (!Number.isSafeInteger(nivel)) return null;
  const sopa = await ctx.nivel('sopa', dificultad, nivel);
  if (!sopa) return null;
  const lado = sopa.lado;

  let halladas = []; // palabras encontradas, en el orden en que se hallaron
  let pistas = 0, segundosPrevios = 0;
  const guardado = ctx.progreso.enCurso('sopa');
  if (guardado && guardado.dificultad === dificultad && guardado.nivel === nivel && Array.isArray(guardado.halladas)) {
    halladas = guardado.halladas.filter((p) => sopa.palabras.some((o) => o.palabra === p));
    pistas = guardado.pistas || 0;
    segundosPrevios = guardado.segundos || 0;
  }
  const reloj = crearReloj(segundosPrevios);

  let primera = null; // [fila, columna] de la primera letra marcada
  let pistaEn = null, pistaPalabra = null, mensaje = '', terminado = false;

  const guardar = () => {
    if (terminado || !halladas.length) return;
    ctx.progreso.guardarEnCurso('sopa', {
      dificultad, nivel, halladas, pistas, segundos: Math.round(reloj.segundos()), cuando: Date.now(),
    });
  };

  // ---------- armar la pantalla ----------

  const celdas = [];
  for (let f = 0; f < lado; f++) {
    for (let c = 0; c < lado; c++) {
      celdas.push(h('button', {
        type: 'button', class: 'so-celda', 'data-celda': `${f},${c}`,
        onclick: () => tocarLetra(f, c),
      }, sopa.filas[f][c]));
    }
  }
  const trazos = h('div', { class: 'so-trazos', 'aria-hidden': 'true' });
  const cuadricula = h('div', { class: 'so-cuadricula', style: { '--lado': lado }, role: 'group', 'aria-label': 'Sopa de letras' }, trazos, celdas);
  const aviso = h('p', { class: 'aviso', role: 'status', 'aria-live': 'polite' });
  const lista = h('ul', { class: 'so-lista', 'aria-label': 'Palabras para buscar' });
  const btnDeshacer = boton('Deshacer', { icono: 'deshacer', 'data-accion': 'deshacer', onclick: deshacer });
  const btnPista = boton('Pista', { icono: 'pista', 'data-accion': 'pista', onclick: darPista });

  const nodo = h('div', { class: 'juego juego-sopa' },
    barra(ctx, { titulo: `Sopa ${NOMBRE_DIFICULTAD[dificultad].toLowerCase()}`, sub: `Nivel ${nivel}` }),
    h('p', { class: 'so-tema' }, h('span', {}, 'Tema: '), h('strong', {}, sopa.tema)),
    h('div', { class: 'zona-cuadrada' }, cuadricula),
    aviso,
    lista,
    h('div', { class: 'acciones acciones-2' }, btnDeshacer, btnPista),
  );

  // ---------- pintar ----------

  function pintar() {
    const tono = new Map(halladas.map((p, k) => [p, k % RESALTADORES]));

    // resaltador sobre las palabras halladas
    trazos.innerHTML = `<svg viewBox="0 0 ${lado} ${lado}">${halladas.map((p) => {
      const cs = sopa.palabras.find((o) => o.palabra === p).celdas;
      const [f1, c1] = cs[0], [f2, c2] = cs[cs.length - 1];
      return `<line class="tono-${tono.get(p)}" x1="${c1 + 0.5}" y1="${f1 + 0.5}" x2="${c2 + 0.5}" y2="${f2 + 0.5}"/>`;
    }).join('')}</svg>`;

    const enPalabra = new Set();
    for (const p of halladas) for (const [f, c] of sopa.palabras.find((o) => o.palabra === p).celdas) enPalabra.add(f * lado + c);
    celdas.forEach((el, k) => {
      const f = Math.floor(k / lado), c = k % lado;
      const esPrimera = primera && primera[0] === f && primera[1] === c;
      const esPista = pistaEn && pistaEn[0] === f && pistaEn[1] === c;
      el.className = `so-celda${esPrimera ? ' primera' : ''}${esPista ? ' con-pista' : ''}${enPalabra.has(k) ? ' hallada' : ''}`;
      el.setAttribute('aria-label', `${sopa.filas[f][c]}, fila ${f + 1}, columna ${c + 1}${esPrimera ? ', marcada' : ''}`);
    });

    lista.replaceChildren(...sopa.palabras.map((p) => {
      const ya = tono.has(p.palabra);
      return h('li', {
        class: `so-palabra${ya ? ` hallada tono-${tono.get(p.palabra)}` : ''}${pistaPalabra === p.palabra ? ' con-pista' : ''}`,
        'data-palabra': p.palabra,
      }, ya && icono('listo'), h('span', {}, p.mostrar), ya && h('span', { class: 'oculto' }, ' (encontrada)'));
    }));

    btnDeshacer.classList.toggle('sin-uso', !halladas.length && !primera);

    let texto = mensaje;
    if (!texto) {
      const faltan = sopa.palabras.length - halladas.length;
      if (primera) texto = 'Ahora toca la última letra de la palabra.';
      else if (!halladas.length) texto = 'Toca la primera letra de una palabra y después la última.';
      else texto = faltan === 1 ? 'Falta 1 palabra.' : `Faltan ${faltan} palabras.`;
    }
    aviso.textContent = texto;
  }

  // ---------- jugadas ----------

  function tocarLetra(f, c) {
    if (terminado) return;
    mensaje = '';
    if (!primera) {
      primera = [f, c];
      pistaEn = null;
      sonido.toque();
      return pintar();
    }
    if (primera[0] === f && primera[1] === c) { // tocar otra vez la primera la desmarca
      primera = null;
      sonido.toque();
      return pintar();
    }
    const hallada = comprobar(sopa, primera, [f, c], new Set(halladas));
    primera = null;
    reloj.marcar();
    if (hallada) {
      halladas.push(hallada.palabra);
      pistaEn = null; pistaPalabra = null;
      if (halladas.length === sopa.palabras.length) return terminar();
      mensaje = `¡«${hallada.mostrar}»! ${faltanTexto()}`;
      sonido.acierto();
      guardar();
    } else {
      mensaje = 'Ahí no hay una palabra de la lista. Prueba otra vez.';
      sonido.no();
    }
    pintar();
  }

  function faltanTexto() {
    const faltan = sopa.palabras.length - halladas.length;
    return faltan === 1 ? 'Falta 1 palabra.' : `Faltan ${faltan} palabras.`;
  }

  function deshacer() {
    if (terminado) return;
    pistaEn = null; pistaPalabra = null;
    if (primera) {
      primera = null;
      mensaje = 'Listo, se soltó la letra marcada.';
    } else if (halladas.length) {
      const p = halladas.pop();
      const mostrar = sopa.palabras.find((o) => o.palabra === p).mostrar;
      mensaje = `Listo, «${mostrar}» volvió a la lista.`;
      if (halladas.length) guardar(); else ctx.progreso.borrarEnCurso('sopa');
    } else {
      mensaje = 'No hay nada que deshacer.';
    }
    sonido.toque();
    reloj.marcar();
    pintar();
  }

  function darPista() {
    if (terminado) return;
    const p = pedirPista(sopa, new Set(halladas));
    if (!p) return;
    pistas++;
    primera = null;
    pistaEn = p.celda; pistaPalabra = p.palabra.palabra; mensaje = p.texto;
    sonido.acierto();
    reloj.marcar();
    if (halladas.length) guardar();
    pintar();
  }

  function terminar() {
    terminado = true;
    pintar();
    const resultado = ctx.progreso.registrar('sopa', dificultad, nivel, { segundos: Math.max(1, reloj.segundos()), pistas });
    ctx.terminar({ juego: 'sopa', dificultad, nivel, resultado });
  }

  pintar();
  return { nodo, salir: guardar, alVolver: () => reloj.retomar() };
}

// Pantallas que no son un juego: inicio, escoger dificultad y nivel, fin de nivel, sellos y ajustes.

import { h, boton, barra, icono, NOMBRE_DIFICULTAD, NOMBRE_JUEGO, nombrePartida, rutaPartida } from '../util.js';
import { dibujoFicha, TIPOS_DIBUJADOS } from '../fichas.js';
import { CATALOGO } from '../logica/solitario.js';
import { sonido } from '../sonido.js';

const DIFICULTADES = ['facil', 'medio', 'dificil'];

const DETALLE = {
  sudoku: {
    facil: 'Para empezar con calma.',
    medio: 'Pide pensar un poco más.',
    dificil: 'Para cuando ya le cogiste el tiro.',
  },
  sopa: {
    facil: '6 palabras, derechas y hacia abajo.',
    medio: '8 palabras, también en diagonal.',
    dificil: '10 palabras, en todas las direcciones y al revés.',
  },
};

const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
const fechaBonita = (dia) => { const [, m, d] = dia.split('-').map(Number); return `${d} de ${MESES[m - 1]}`; };

// ---------- dibujos pequeños de cada juego (para las tarjetas) ----------

function dibujoJuego(juego) {
  if (juego === 'sudoku') {
    const n = ['5', '', '8', '', '3', '', '1', '', '7'];
    return h('span', { class: 'mini mini-sudoku', 'aria-hidden': 'true' }, h('span', { class: 'mini-hoja' }, n.map((v) => h('span', {}, v))));
  }
  if (juego === 'solitario') {
    return h('span', { class: 'mini mini-solitario', 'aria-hidden': 'true' },
      h('span', { class: 'mini-ficha atras', html: dibujoFicha('pajaro') }),
      h('span', { class: 'mini-ficha', html: dibujoFicha('mango') }));
  }
  const l = ['S', 'O', 'L', 'A', 'R', 'E', 'P', 'A', 'N'];
  return h('span', { class: 'mini mini-sopa', 'aria-hidden': 'true' }, h('span', { class: 'mini-hoja' }, l.map((v, k) => h('span', { class: k < 3 ? 'marcada' : '' }, v))));
}

/** El pocillo de tinto de la portada: peltre blanco con borde azul, y su vapor. */
const POCILLO = `<svg viewBox="0 0 124 112" fill="none" stroke-linecap="round" stroke-linejoin="round">
  <ellipse cx="58" cy="98" rx="42" ry="7" fill="#402C14" opacity=".2"/>
  <g class="vapor" stroke="#474D66" stroke-width="3">
    <path d="M42 34c-6-7 6-12 0-20"/>
    <path d="M58 30c-6-8 6-13 0-22"/>
    <path d="M74 34c-6-7 6-12 0-20"/>
  </g>
  <path d="M88 58c20-4 23 24-4 26" stroke="#1D2440" stroke-width="9"/>
  <path d="M88 58c20-4 23 24-4 26" stroke="#FFFDF8" stroke-width="4.5"/>
  <path d="M27 50h62l-6 38a12 12 0 0 1-12 10H45a12 12 0 0 1-12-10z" fill="#FFFDF8" stroke="#1D2440" stroke-width="3"/>
  <path d="M75 60l-4 28" stroke="#E3D5BB" stroke-width="5"/>
  <path d="M36 62c1 10 2 18 4 25" stroke="#fff" stroke-width="4"/>
  <ellipse cx="58" cy="50" rx="31" ry="8.5" fill="#5B391E" stroke="#2548B8" stroke-width="4.5"/>
  <path d="M40 49c8-3 20-3.500 30-1" stroke="#8A5C36" stroke-width="2.500"/>
  <circle cx="47" cy="78" r="2.600" fill="#1D2440"/>
</svg>`;

/** La partida a medias más reciente (o null). */
function partidaAMedias(ctx) {
  let mejor = null;
  for (const juego of ['sudoku', 'solitario', 'sopa']) {
    const e = ctx.progreso.enCurso(juego);
    if (e && e.nivel && (!mejor || (e.cuando || 0) > (mejor.e.cuando || 0))) mejor = { juego, e };
  }
  return mejor && { juego: mejor.juego, dificultad: mejor.e.dificultad || 'todos', nivel: mejor.e.nivel };
}

const totalHechos = (ctx, juego) => (juego === 'solitario'
  ? Object.keys(ctx.progreso.hechos('solitario', 'todos')).length
  : DIFICULTADES.reduce((s, d) => s + Object.keys(ctx.progreso.hechos(juego, d)).length, 0));

// ---------- Inicio ----------

export function pantallaInicio(ctx) {
  const racha = ctx.progreso.racha();
  const textoRacha = racha === 0 ? 'Juega cuando quieras, sin afán.'
    : racha === 1 ? 'Llevas 1 día jugando. Sin afán.'
      : `Llevas ${racha} días seguidos jugando.`;
  const aMedias = partidaAMedias(ctx);
  const ganados = ctx.progreso.sellos().filter((s) => s.fecha).length;

  const descripcion = {
    sudoku: 'Números del 1 al 9, con lógica.',
    solitario: 'Junta las fichas iguales.',
    sopa: 'Busca las palabras escondidas.',
  };

  const tarjeta = (juego) => {
    const n = totalHechos(ctx, juego);
    return h('button', { type: 'button', class: 'tarjeta', 'data-juego': juego, onclick: () => ctx.ir(juego) },
      dibujoJuego(juego),
      h('span', { class: 'tarjeta-texto' },
        h('span', { class: 'tarjeta-nombre' }, NOMBRE_JUEGO[juego]),
        h('span', { class: 'tarjeta-detalle' }, descripcion[juego]),
        n > 0 && h('span', { class: 'tarjeta-avance' }, icono('listo'), n === 1 ? '1 nivel terminado' : `${n} niveles terminados`)),
    );
  };

  const nodo = h('div', { class: 'pagina inicio' },
    h('header', { class: 'portada' },
      h('div', { class: 'portada-texto' },
        h('h1', { tabindex: '-1' }, 'Ratico'),
        h('p', { class: 'portada-lema' }, 'Un ratico de juegos, sin anuncios.')),
      h('span', { class: 'portada-dibujo', 'aria-hidden': 'true', html: POCILLO }),
    ),
    h('p', { class: 'racha' }, textoRacha),
    aMedias && h('button', {
      type: 'button', class: 'boton principal boton-seguir', 'data-accion': 'seguir',
      onclick: () => ctx.ir(rutaPartida(aMedias.juego, aMedias.dificultad, aMedias.nivel)),
    },
    h('span', { class: 'seguir-texto' },
      h('span', { class: 'seguir-titulo' }, 'Seguir donde iba'),
      h('span', { class: 'seguir-detalle' }, nombrePartida(aMedias.juego, aMedias.dificultad, aMedias.nivel))),
    icono('seguir')),
    h('nav', { class: 'juegos', 'aria-label': 'Juegos' }, ['sudoku', 'solitario', 'sopa'].map(tarjeta)),
    h('div', { class: 'fila-2' },
      boton(ganados ? `Mis sellos (${ganados} de 9)` : 'Mis sellos', { icono: 'sello', 'data-accion': 'sellos', onclick: () => ctx.ir('sellos') }),
      boton('Ajustes', { icono: 'ajustes', 'data-accion': 'ajustes', onclick: () => ctx.ir('ajustes') })),
    h('p', { class: 'promesa' }, 'Sin publicidad. Sin datos. Sin cobros escondidos.'),
  );
  return { nodo };
}

// ---------- Escoger dificultad (sudoku y sopa) ----------

/** La línea del botón grande: los niveles no se acaban, así que nunca dice «de cuántos». */
const lineaDeAvance = (aMedias, sigue) => (aMedias ? `Sigue el nivel ${aMedias}, que quedó a medias`
  : sigue > 1 ? `Vas en el nivel ${sigue}` : 'Nivel 1');

export async function pantallaDificultades(ctx, juego) {
  const enCurso = ctx.progreso.enCurso(juego);

  const bloques = DIFICULTADES.map((dif) => {
    const sigue = ctx.progreso.siguiente(juego, dif); // el primero sin terminar: siempre hay uno
    const aMedias = enCurso && enCurso.dificultad === dif ? enCurso.nivel : null;
    const nivel = aMedias || sigue;
    const linea = lineaDeAvance(aMedias, sigue);
    return h('section', { class: 'dificultad' },
      h('button', {
        type: 'button', class: 'boton boton-dificultad', 'data-dificultad': dif,
        onclick: () => ctx.ir(rutaPartida(juego, dif, nivel)),
      },
      h('span', { class: 'dif-texto' },
        h('span', { class: 'dif-nombre' }, NOMBRE_DIFICULTAD[dif],
          h('span', { class: 'dif-puntos', 'aria-hidden': 'true' }, DIFICULTADES.map((_, k) => h('i', { class: k <= DIFICULTADES.indexOf(dif) ? 'lleno' : '' })))),
        h('span', { class: 'dif-detalle' }, DETALLE[juego][dif]),
        h('span', { class: 'dif-linea' }, linea)),
      icono('seguir')),
      boton('Escoger otro nivel', { icono: 'niveles', clase: 'boton-suave', 'data-niveles': dif, onclick: () => ctx.ir(`${juego}/${dif}`) }),
    );
  });

  const nodo = h('div', { class: 'pagina' },
    barra(ctx, { titulo: NOMBRE_JUEGO[juego], sub: '¿Qué tan difícil lo quieres?' }),
    bloques,
  );
  return { nodo };
}

// ---------- Lista de niveles ----------

// Los niveles no se acaban, así que la lista va por hojas de 20, como las del cuadernillo.
// Se abre en la hoja donde va el jugador; «Anteriores» y «Siguientes» pasan la hoja, y debajo
// quedan a la vista los atajos para volver al nivel 1 o a donde va. Todos los niveles se pueden
// tocar: los terminados, para repetirlos, y los de más adelante, para adelantarse.
const POR_HOJA = 20;

function rejillaNiveles(ctx, juego, dificultad) {
  const hechos = ctx.progreso.hechos(juego, dificultad);
  const sigue = ctx.progreso.siguiente(juego, dificultad);
  const enCurso = ctx.progreso.enCurso(juego);
  const aMedias = enCurso && (enCurso.dificultad || 'todos') === dificultad ? enCurso.nivel : null;
  const voy = aMedias || sigue;
  const hojaDe = (n) => Math.floor((n - 1) / POR_HOJA);
  const hojaMia = hojaDe(voy);
  let hoja = hojaMia;

  const rotulo = h('p', { class: 'hoja-rotulo', role: 'status', 'aria-live': 'polite' });
  const rejilla = h('div', { class: 'niveles' });
  const btnAntes = boton('Anteriores', { icono: 'volver', clase: 'pasar-antes', 'data-accion': 'hoja-anterior', onclick: () => pasar(hoja - 1) });
  const btnDespues = boton('Siguientes', { icono: 'seguir', clase: 'pasar-despues', 'data-accion': 'hoja-siguiente', onclick: () => pasar(hoja + 1) });
  const btnDondeVoy = boton(`Ir a donde voy: nivel ${voy}`, { icono: 'seguir', clase: 'boton-suave', 'data-accion': 'hoja-donde-voy', onclick: () => pasar(hojaMia) });
  const btnPrincipio = boton('Ir al nivel 1', { icono: 'volver', clase: 'boton-suave', 'data-accion': 'hoja-principio', onclick: () => pasar(0) });

  function pasar(a) {
    const antes = hoja;
    hoja = Math.max(0, a);
    if (hoja === antes) return;
    sonido.toque();
    pintar(hoja > antes ? 'adelante' : 'atras');
  }

  function pintar(hacia) {
    const primero = hoja * POR_HOJA + 1, ultimo = primero + POR_HOJA - 1;
    rotulo.textContent = `Niveles ${primero} a ${ultimo}`;
    const celdas = [];
    for (let n = primero; n <= ultimo; n++) {
      const hecho = !!hechos[n];
      const estado = hecho ? 'terminado' : n === aMedias ? 'a medias' : n === sigue ? 'el que sigue' : 'sin hacer';
      celdas.push(h('button', {
        type: 'button', class: `nivel${hecho ? ' hecho' : ''}${n === sigue ? ' sigue' : ''}${n === aMedias ? ' a-medias' : ''}${n > 99 ? ' largo' : ''}${n > 999 ? ' muy-largo' : ''}`,
        'data-nivel': n, 'aria-label': `Nivel ${n}, ${estado}`,
        onclick: () => ctx.ir(rutaPartida(juego, dificultad, n)),
      }, h('span', { class: 'nivel-num' }, String(n)), hecho && icono('listo')));
    }
    rejilla.replaceChildren(...celdas);
    rejilla.classList.remove('pasa-adelante', 'pasa-atras');
    if (hacia) { void rejilla.offsetWidth; rejilla.classList.add(`pasa-${hacia}`); }
    // en la primera hoja no hay anteriores: el botón guarda su puesto, para que «Siguientes» no se mueva
    btnAntes.classList.toggle('sin-lugar', hoja === 0);
    btnAntes.disabled = hoja === 0;
    btnDondeVoy.hidden = hoja === hojaMia;
    btnPrincipio.hidden = hoja < 2;
  }

  pintar();
  return h('div', { class: 'lista-niveles' },
    rotulo,
    rejilla,
    h('div', { class: 'pasar', role: 'group', 'aria-label': 'Pasar la hoja' }, btnAntes, btnDespues),
    h('div', { class: 'atajos' }, btnDondeVoy, btnPrincipio));
}

const leyenda = () => h('p', { class: 'leyenda' },
  h('span', { class: 'leyenda-hecho' }, icono('listo'), 'Ya lo terminaste'),
  h('span', { class: 'leyenda-sigue' }, h('i', {}), 'El que sigue'));

export async function pantallaNiveles(ctx, juego, dificultad) {
  const nodo = h('div', { class: 'pagina' },
    barra(ctx, { titulo: `${NOMBRE_JUEGO[juego]}: ${NOMBRE_DIFICULTAD[dificultad].toLowerCase()}`, sub: 'Toca el nivel que quieras jugar.' }),
    leyenda(),
    rejillaNiveles(ctx, juego, dificultad),
  );
  return { nodo };
}

// ---------- Entrada del solitario (un solo camino, sin último nivel) ----------

export async function pantallaSolitarioEntrada(ctx) {
  const enCurso = ctx.progreso.enCurso('solitario');
  const aMedias = (enCurso && enCurso.nivel) || null;
  const sigue = ctx.progreso.siguiente('solitario', 'todos'); // el primero sin terminar: siempre hay uno
  const nivel = aMedias || sigue;
  const linea = lineaDeAvance(aMedias, sigue);

  const nodo = h('div', { class: 'pagina' },
    barra(ctx, { titulo: 'Solitario de fichas', sub: 'Junta las fichas iguales hasta limpiar el tablero.' }),
    h('button', {
      type: 'button', class: 'boton principal boton-dificultad', 'data-accion': 'jugar',
      onclick: () => ctx.ir(rutaPartida('solitario', 'todos', nivel)),
    },
    h('span', { class: 'dif-texto' },
      h('span', { class: 'dif-nombre' }, 'Jugar'),
      h('span', { class: 'dif-linea' }, linea)),
    icono('seguir')),
    h('div', { class: 'como' },
      h('h2', {}, 'Cómo se juega'),
      h('ol', {},
        h('li', {}, 'Toca una ficha libre, que no tenga otra encima.'),
        h('li', {}, 'La ficha pasa a la bandeja. Cuando llegan dos iguales, se van.'),
        h('li', {}, 'Si la bandeja se llena, deshaces y pruebas otra. Sin límite.'))),
    h('h2', { class: 'subtitulo' }, 'Escoger otro nivel'),
    leyenda(),
    rejillaNiveles(ctx, 'solitario', 'todos'),
  );
  return { nodo };
}

// ---------- Fin de nivel ----------

// El sello de «nivel terminado»: cae, se estampa en verde y le salen rayos de resaltador.
const SELLO_FIN = (() => {
  const rayos = [];
  for (let k = 0; k < 12; k++) {
    const a = (k * 30 - 90) * Math.PI / 180, r1 = k % 2 ? 68 : 66, r2 = k % 2 ? 76 : 80;
    rayos.push(`<line x1="${(84 + r1 * Math.cos(a)).toFixed(1)}" y1="${(84 + r1 * Math.sin(a)).toFixed(1)}" x2="${(84 + r2 * Math.cos(a)).toFixed(1)}" y2="${(84 + r2 * Math.sin(a)).toFixed(1)}"/>`);
  }
  return `<svg viewBox="0 0 168 168" fill="none" stroke-linecap="round" stroke-linejoin="round">
    <g class="fin-rayos" stroke="#E0A21B" stroke-width="5">${rayos.join('')}</g>
    <g class="fin-tinta" stroke="#1F6B47">
      <circle cx="84" cy="84" r="54" fill="#D8EFDE" stroke-width="6"/>
      <circle cx="84" cy="84" r="44" stroke-width="2.200" stroke-dasharray="2.500 6"/>
      <path d="M61 86l16 16 31-34" stroke-width="11"/>
    </g>
  </svg>`;
})();

export function pantallaFin(ctx, fin) {
  const { juego, dificultad, nivel, resultado } = fin;
  // Siempre hay un siguiente: el que viene después o, si ya estaba hecho (venía de repetir uno), el primero sin terminar.
  const sigue = !ctx.progreso.hechos(juego, dificultad)[nivel + 1] ? nivel + 1 : ctx.progreso.siguiente(juego, dificultad);
  const racha = resultado.racha;

  const nodo = h('div', { class: 'pagina fin' },
    h('div', { class: 'fin-sello', 'aria-hidden': 'true', html: SELLO_FIN }),
    h('p', { class: 'fin-cual' }, `${nombrePartida(juego, dificultad, nivel)}`),
    h('h1', { tabindex: '-1', class: 'fin-mensaje' }, resultado.mensaje),
    h('p', { class: 'fin-detalle' }, resultado.detalle),
    racha >= 2 && h('p', { class: 'fin-racha' }, `Llevas ${racha} días seguidos jugando.`),
    resultado.sellosNuevos.length > 0 && h('section', { class: 'fin-sellos' },
      h('h2', {}, resultado.sellosNuevos.length === 1 ? 'Ganaste un sello' : `Ganaste ${resultado.sellosNuevos.length} sellos`),
      h('ul', { class: 'album' }, resultado.sellosNuevos.map((s) => filaSello({ ...s, fecha: 'hoy' }, true)))),
    h('div', { class: 'fin-botones' },
      boton(`Siguiente: nivel ${sigue}`, { icono: 'seguir', clase: 'principal boton-grande', 'data-accion': 'siguiente', 'data-nivel': sigue, onclick: () => ctx.reemplazar(rutaPartida(juego, dificultad, sigue)) }),
      boton('Volver al inicio', { icono: 'casa', clase: 'boton-grande', 'data-accion': 'inicio', onclick: () => ctx.alInicio() })),
  );
  return { nodo };
}

// ---------- Mis sellos ----------

const CARA_SELLO = {
  primero: ['1', 'nivel'],
  cinco: ['5', 'niveles'],
  diez: ['10', 'niveles'],
  veinticinco: ['25', 'niveles'],
  'sin-pistas': [null, 'solo'],
  'los-tres': ['3', 'juegos'],
  'racha-3': ['3', 'días'],
  'racha-7': ['7', 'días'],
  'sudoku-dificil': ['9×9', 'difícil'],
};
const FAMILIA = {
  primero: 'a', cinco: 'a', diez: 'a', veinticinco: 'a',
  'sin-pistas': 'b', 'los-tres': 'b', 'sudoku-dificil': 'b',
  'racha-3': 'c', 'racha-7': 'c',
};
const COMO_SE_GANA = {
  primero: 'Termina tu primer nivel.',
  cinco: 'Termina cinco niveles.',
  diez: 'Termina diez niveles.',
  veinticinco: 'Termina veinticinco niveles.',
  'sin-pistas': 'Termina un nivel sin pedir pistas.',
  'los-tres': 'Juega los tres juegos.',
  'racha-3': 'Juega tres días seguidos.',
  'racha-7': 'Juega siete días seguidos.',
  'sudoku-dificil': 'Termina un sudoku difícil.',
};

function dibujoSello(s, ganado) {
  const [grande, chico] = CARA_SELLO[s.id] || ['★', ''];
  return h('div', { class: `sello ${ganado ? 'ganado' : 'falta'} familia-${FAMILIA[s.id] || 'a'}`, 'aria-hidden': 'true' },
    h('div', { class: 'sello-cara' },
      grande ? h('span', { class: `sello-grande${grande.length > 2 ? ' largo' : ''}` }, grande) : icono('lapiz'),
      h('span', { class: 'sello-chico' }, chico)));
}

function filaSello(s, ganado) {
  return h('li', { class: `album-fila${ganado ? ' ganado' : ' falta'}`, 'data-sello': s.id },
    dibujoSello(s, ganado),
    h('div', { class: 'album-texto' },
      h('p', { class: 'album-nombre' }, s.nombre),
      h('p', { class: 'album-detalle' }, ganado ? s.descripcion : `Te falta: ${(COMO_SE_GANA[s.id] || s.descripcion).replace(/^./, (c) => c.toLowerCase())}`),
      ganado && s.fecha && s.fecha !== 'hoy' && h('p', { class: 'album-fecha' }, `Lo ganaste el ${fechaBonita(s.fecha)}.`)));
}

export function pantallaSellos(ctx) {
  const sellos = ctx.progreso.sellos();
  const ganados = sellos.filter((s) => s.fecha).length;
  const resumen = ganados === 0 ? 'Aquí se van pegando los sellos que ganes. Aún no hay ninguno.'
    : ganados === 9 ? '¡Álbum lleno! Tienes los 9 sellos.'
      : ganados === 1 ? 'Tienes 1 sello de 9.' : `Tienes ${ganados} sellos de 9.`;
  const nodo = h('div', { class: 'pagina' },
    barra(ctx, { titulo: 'Mis sellos', sub: resumen }),
    h('ul', { class: 'album' }, sellos.map((s) => filaSello(s, !!s.fecha))),
  );
  return { nodo };
}

// ---------- Ajustes ----------

export function pantallaAjustes(ctx) {
  const cuerpo = h('div', { class: 'ajustes' });

  function pintar(confirmando = false, aviso = '') {
    const a = ctx.progreso.ajustes();
    const opcion = (texto, activo, datos, alTocar) => h('button', {
      type: 'button', class: `boton opcion${activo ? ' activa' : ''}`, 'aria-pressed': String(activo), ...datos, onclick: alTocar,
    }, activo && icono('listo'), h('span', { class: 'boton-texto' }, texto));

    cuerpo.replaceChildren(
      h('section', { class: 'ajuste' },
        h('h2', {}, 'Tamaño de la letra'),
        h('div', { class: 'fila-2' },
          opcion('Grande', a.letra !== 'muy-grande', { 'data-letra': 'grande' }, () => { ctx.cambiarLetra('grande'); pintar(); }),
          opcion('Muy grande', a.letra === 'muy-grande', { 'data-letra': 'muy-grande' }, () => { ctx.cambiarLetra('muy-grande'); pintar(); })),
        h('p', { class: 'ajuste-muestra' }, 'Así se ve la letra en toda la app.')),
      h('section', { class: 'ajuste' },
        h('h2', {}, 'Sonido'),
        h('div', { class: 'fila-2' },
          opcion('Con sonido', a.sonido !== false, { 'data-sonido': 'si' }, () => { ctx.cambiarSonido(true); sonido.acierto(); pintar(); }),
          opcion('Sin sonido', a.sonido === false, { 'data-sonido': 'no' }, () => { ctx.cambiarSonido(false); pintar(); })),
        h('p', { class: 'ajuste-muestra' }, 'Son sonidos cortos y suaves. No hay música.')),
      h('section', { class: 'ajuste nota-promesa' },
        h('h2', {}, 'Tu tranquilidad'),
        h('p', {}, 'Esta app no tiene publicidad y no envía tus datos a ninguna parte. Todo se guarda en este celular.')),
      h('section', { class: 'ajuste' },
        h('h2', {}, 'Empezar de cero'),
        aviso && h('p', { class: 'ajuste-aviso', role: 'status' }, aviso),
        confirmando
          ? h('div', { class: 'confirmar', role: 'group', 'aria-label': 'Confirmar' },
            h('p', {}, '¿Seguro? Se borran los niveles terminados, los sellos y las partidas a medias. No se puede deshacer.'),
            boton('No, dejar todo como está', { clase: 'principal boton-grande', 'data-accion': 'no-borrar', onclick: () => pintar(false) }),
            boton('Sí, borrar todo', { clase: 'boton-cuidado boton-grande', 'data-accion': 'si-borrar', onclick: () => { ctx.borrarTodo(); pintar(false, 'Listo. La app quedó como nueva.'); } }))
          : [
            h('p', {}, 'Borra el avance y deja la app como recién instalada.'),
            boton('Empezar de cero', { icono: 'reiniciar', clase: 'boton-grande', 'data-accion': 'empezar-de-cero', onclick: () => pintar(true) }),
          ]),
    );
  }

  pintar();
  const nodo = h('div', { class: 'pagina' }, barra(ctx, { titulo: 'Ajustes' }), cuerpo);
  return { nodo };
}

// ---------- Muestra de las fichas (para revisar los dibujos; no tiene enlace desde la app) ----------

export function pantallaMuestra(ctx) {
  const nombres = Object.fromEntries(CATALOGO.map((c) => [c.id, c.nombre]));
  const nodo = h('div', { class: 'pagina' },
    barra(ctx, { titulo: 'Las 24 fichas' }),
    h('div', { class: 'muestra' }, TIPOS_DIBUJADOS.map((t) => h('div', { class: 'muestra-una' },
      h('span', { class: 'muestra-ficha', html: dibujoFicha(t) }),
      h('span', { class: 'muestra-ficha tapada', html: dibujoFicha(t) }),
      h('span', {}, nombres[t] || t)))),
  );
  return { nodo };
}

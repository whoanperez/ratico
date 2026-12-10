// Ayudas pequeñas para armar las pantallas (sin librerías).

/** Crea un elemento: h('button', { class: 'boton', onclick: f }, 'Texto') */
export function h(tag, props, ...hijos) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k === 'class') el.className = v;
    else if (k === 'html') el.innerHTML = v;
    else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'style') for (const [p, val] of Object.entries(v)) el.style.setProperty(p, String(val));
    else el.setAttribute(k, v === true ? '' : String(v));
  }
  for (const c of hijos.flat(Infinity)) {
    if (c == null || c === false) continue;
    el.append(c.nodeType ? c : document.createTextNode(String(c)));
  }
  return el;
}

const TRAZOS = {
  volver: '<path d="M19 12H6M11 6l-6 6 6 6"/>',
  seguir: '<path d="M5 12h13M13 6l6 6-6 6"/>',
  deshacer: '<path d="M8 4L3 9l5 5M3 9h11a6 6 0 0 1 0 12h-3"/>',
  pista: '<path d="M9 18h6M10 21.5h4M12 3a6 6 0 0 0-4 10.5c.8.8 1 1.5 1 2.5h6c0-1 .2-1.7 1-2.5A6 6 0 0 0 12 3z"/>',
  lapiz: '<path d="M4 20l1-4L16 5l3 3L8 19l-4 1zM14 7l3 3"/>',
  borrar: '<path d="M4 16l9-9 6 6-6 6H8l-4-3zM9.5 10.5l6 6M13 19h7"/>',
  reiniciar: '<path d="M4 12a8 8 0 1 0 3-6.2M4 4v5h5"/>',
  sello: '<circle cx="12" cy="9" r="6"/><path d="M8.5 14l-1.5 7 5-3 5 3-1.5-7"/>',
  ajustes: '<path d="M4 7h9M19 7h1M4 17h1M11 17h9"/><circle cx="16" cy="7" r="2.6"/><circle cx="8" cy="17" r="2.6"/>',
  listo: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
  casa: '<path d="M4 11l8-7 8 7M6 10v10h12V10"/>',
  niveles: '<rect x="4" y="4" width="6.5" height="6.5" rx="1"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1"/>',
};

/** Ícono de trazo. Siempre acompaña a una palabra: va oculto para los lectores de pantalla. */
export function icono(nombre) {
  return h('span', {
    class: 'icono', 'aria-hidden': 'true',
    html: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">${TRAZOS[nombre]}</svg>`,
  });
}

/** Botón con ícono y palabra. */
export function boton(texto, { icono: ic, clase = '', ...resto } = {}) {
  return h('button', { type: 'button', class: `boton ${clase}`, ...resto }, ic && icono(ic), h('span', { class: 'boton-texto' }, texto));
}

/** Barra de arriba de todas las pantallas: «Volver» con palabra y el título. */
export function barra(ctx, { titulo, sub, alVolver }) {
  return h('header', { class: 'barra' },
    boton('Volver', { icono: 'volver', clase: 'boton-volver', 'data-accion': 'volver', onclick: alVolver || (() => ctx.volver()) }),
    h('div', { class: 'barra-titulo' },
      h('h1', { tabindex: '-1' }, titulo),
      sub && h('p', {}, sub)),
  );
}

/**
 * Mide el tiempo de juego por dentro, sin mostrarlo.
 * Solo cuenta el tiempo entre jugadas, y si pasa más de un minuto sin tocar nada, deja de contar
 * (soltar el celular un rato no daña el promedio).
 */
export function crearReloj(inicial = 0) {
  let seg = inicial, ultimo = Date.now();
  return {
    marcar() { const a = Date.now(); seg += Math.min((a - ultimo) / 1000, 60); ultimo = a; },
    retomar() { ultimo = Date.now(); },
    segundos: () => seg,
  };
}

export const NOMBRE_DIFICULTAD = { facil: 'Fácil', medio: 'Medio', dificil: 'Difícil', todos: '' };
export const NOMBRE_JUEGO = { sudoku: 'Sudoku', solitario: 'Solitario de fichas', sopa: 'Sopa de letras' };

/** «Sudoku fácil, nivel 3» */
export function nombrePartida(juego, dificultad, nivel) {
  const dif = dificultad && dificultad !== 'todos' ? ` ${NOMBRE_DIFICULTAD[dificultad].toLowerCase()}` : '';
  return `${NOMBRE_JUEGO[juego]}${dif}, nivel ${nivel}`;
}

/** Ruta de una partida: sudoku/facil/3 o solitario/7 */
export function rutaPartida(juego, dificultad, nivel) {
  return juego === 'solitario' ? `solitario/${nivel}` : `${juego}/${dificultad}/${nivel}`;
}

/**
 * Le dice a la zona del tablero cuánto espacio tiene (en --zw y --zh),
 * para que el tablero se acomode entero en la pantalla.
 */
export function medirZona(zona) {
  const medir = () => {
    zona.style.setProperty('--zw', `${zona.clientWidth}px`);
    zona.style.setProperty('--zh', `${zona.clientHeight}px`);
  };
  if (typeof ResizeObserver !== 'undefined') new ResizeObserver(medir).observe(zona);
  requestAnimationFrame(medir);
  return zona;
}

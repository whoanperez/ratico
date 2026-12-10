// Ratico: arranque, navegación entre pantallas y ajustes generales.
// La navegación usa el historial del navegador: el botón «atrás» de Android vuelve a la pantalla anterior.

import { crearProgreso } from './logica/progreso.js';
import { crearNiveles } from './logica/niveles.js';
import { sonido } from './sonido.js';
import { h, boton } from './util.js';
import {
  pantallaInicio, pantallaDificultades, pantallaNiveles, pantallaSolitarioEntrada,
  pantallaFin, pantallaSellos, pantallaAjustes, pantallaMuestra,
} from './pantallas/menus.js';
import { pantallaSudoku } from './pantallas/sudoku.js';
import { pantallaSolitario } from './pantallas/solitario.js';
import { pantallaSopa } from './pantallas/sopa.js';

const progreso = crearProgreso();
const lienzo = document.getElementById('pantalla');
const DIFICULTADES = ['facil', 'medio', 'dificil'];

// ---------- datos (niveles ya generados; quedan guardados para jugar sin internet) ----------

const cacheDatos = {};
function datos(nombre) {
  cacheDatos[nombre] ||= fetch(`datos/${nombre}.json`).then((r) => {
    if (!r.ok) throw new Error(`No se pudo leer datos/${nombre}.json`);
    return r.json();
  }).catch((e) => { delete cacheDatos[nombre]; throw e; });
  return cacheDatos[nombre];
}

// Niveles sin fin: los primeros vienen en datos/; del siguiente en adelante los crea el motor aquí mismo.
const niveles = crearNiveles(datos);

// ---------- ajustes ----------

function aplicarAjustes() {
  const a = progreso.ajustes();
  document.documentElement.dataset.letra = a.letra === 'muy-grande' ? 'muy-grande' : 'grande';
  sonido.activar(a.sonido !== false);
}

// ---------- navegación ----------

const rutaActual = () => decodeURIComponent(location.hash.replace(/^#\/?/, ''));
const profundidad = () => (history.state && history.state.n) || 0;

let actual = null; // pantalla visible: { nodo, salir }
let ultimoFin = null; // resultado del último nivel terminado
let turno = 0;

function ir(ruta) {
  history.pushState({ n: profundidad() + 1 }, '', `#/${ruta}`);
  mostrar();
}
function reemplazar(ruta) {
  history.replaceState({ n: profundidad() }, '', `#/${ruta}`);
  mostrar();
}
function volver() {
  if (profundidad() > 0) history.back(); else reemplazar('');
}
function alInicio() {
  const n = profundidad();
  if (n > 0) history.go(-n); else reemplazar('');
}

const ctx = {
  progreso, datos, ir, reemplazar, volver, alInicio,
  // ctx.nivel(juego, dificultad, n): el nivel n (hecho o nuevo). ctx.base(juego, dificultad): cuántos vienen hechos.
  // Para el solitario la dificultad es 'todos'. No hay último nivel: siempre existe el n + 1.
  nivel: niveles.nivel,
  base: niveles.base,
  terminar(fin) { ultimoFin = fin; sonido.fin(); reemplazar('fin'); },
  cambiarLetra(valor) { progreso.cambiarAjuste('letra', valor); aplicarAjustes(); },
  cambiarSonido(valor) { progreso.cambiarAjuste('sonido', valor); aplicarAjustes(); },
  borrarTodo() { progreso.borrarTodo(); ultimoFin = null; aplicarAjustes(); },
};

async function armar(ruta) {
  const [a, b, c] = ruta.split('/');
  const num = (t) => (/^\d+$/.test(t || '') ? Number(t) : null);
  if (!a) return pantallaInicio(ctx);
  if (a === 'sellos') return pantallaSellos(ctx);
  if (a === 'ajustes') return pantallaAjustes(ctx);
  if (a === 'muestra') return pantallaMuestra(ctx);
  if (a === 'fin') return ultimoFin ? pantallaFin(ctx, ultimoFin) : null;
  if (a === 'solitario') {
    if (!b) return pantallaSolitarioEntrada(ctx);
    return num(b) ? pantallaSolitario(ctx, num(b)) : null;
  }
  if (a === 'sudoku' || a === 'sopa') {
    if (!b) return pantallaDificultades(ctx, a);
    if (!DIFICULTADES.includes(b)) return null;
    if (!c) return pantallaNiveles(ctx, a, b);
    if (!num(c)) return null;
    return a === 'sudoku' ? pantallaSudoku(ctx, b, num(c)) : pantallaSopa(ctx, b, num(c));
  }
  return null;
}

async function mostrar() {
  const miTurno = ++turno;
  if (actual && actual.salir) { try { actual.salir(); } catch { /* nada */ } }
  actual = null;
  let pantalla;
  try {
    pantalla = await armar(rutaActual());
  } catch (e) {
    console.error(e);
    pantalla = pantallaError();
  }
  if (miTurno !== turno) return; // mientras cargaba se pidió otra pantalla
  if (!pantalla) { reemplazar(''); return; }
  actual = pantalla;
  lienzo.replaceChildren(pantalla.nodo);
  window.scrollTo(0, 0);
  const titulo = lienzo.querySelector('h1');
  if (titulo) titulo.focus({ preventScroll: true });
}

function pantallaError() {
  return {
    nodo: h('div', { class: 'pagina' },
      h('h1', { tabindex: '-1' }, 'Algo no cargó'),
      h('p', {}, 'No se pudo abrir esta pantalla. Vuelve al inicio y prueba otra vez.'),
      boton('Volver al inicio', { icono: 'casa', clase: 'principal boton-grande', onclick: () => alInicio() })),
  };
}

window.addEventListener('popstate', mostrar);

// Guardar sola la partida al salir de la app o al apagar la pantalla.
const guardarAlSalir = () => { if (actual && actual.salir) { try { actual.salir(); } catch { /* nada */ } } };
window.addEventListener('pagehide', guardarAlSalir);
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') guardarAlSalir();
  else if (actual && actual.alVolver) actual.alVolver();
});

// ---------- arranque ----------

aplicarAjustes();

// Si la app se abre directo en un juego (por ejemplo, al recargar), se pone el inicio debajo
// para que «atrás» vuelva al inicio en vez de cerrar la app.
if (!history.state) {
  const ruta = rutaActual();
  history.replaceState({ n: 0 }, '', '#/');
  if (ruta && ruta !== 'fin') history.pushState({ n: 1 }, '', `#/${ruta}`);
}
mostrar();

// Que abra sin internet: el servicio guarda todos los archivos en el celular.
// Dentro de la app de Android (Capacitor) los archivos ya vienen en la app: ahí el servicio
// estorba (la primera vez tras actualizar mostraría la versión vieja), así que no se usa y se
// borra el que haya quedado de versiones anteriores. Solo la página web lo usa.
const enAppNativa = !!(window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform());
if ('serviceWorker' in navigator && enAppNativa) {
  navigator.serviceWorker.getRegistrations().then((rs) => {
    if (!rs.length) return;
    Promise.all(rs.map((r) => r.unregister())).then(() => caches.keys())
      .then((ks) => Promise.all(ks.map((k) => caches.delete(k))))
      .then(() => location.reload()); // una sola vez: ya no queda servicio que borrar
  }).catch(() => { /* nada que borrar */ });
} else if ('serviceWorker' in navigator && location.protocol.startsWith('http')) {
  window.addEventListener('load', () => { navigator.serviceWorker.register('sw.js').catch(() => { /* seguirá con internet */ }); });
}

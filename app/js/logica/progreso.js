// Progreso: todo se guarda en el mismo celular (nada sale del aparato).
// Recompensas sanas: se compara con uno mismo, nunca con otros jugadores.

const CLAVE = 'matatiempo.v1';

export const JUEGOS = {
  sudoku: 'Sudoku',
  solitario: 'Solitario de fichas',
  sopa: 'Sopa de letras',
};

export const SELLOS = [
  { id: 'primero', nombre: 'Primer paso', descripcion: 'Terminaste tu primer nivel.' },
  { id: 'cinco', nombre: 'Cinco al hilo', descripcion: 'Cinco niveles terminados.' },
  { id: 'diez', nombre: 'Diez niveles', descripcion: 'Diez niveles terminados.' },
  { id: 'veinticinco', nombre: 'Veinticinco', descripcion: 'Veinticinco niveles terminados.' },
  { id: 'sin-pistas', nombre: 'Por mi cuenta', descripcion: 'Un nivel terminado sin pedir pistas.' },
  { id: 'los-tres', nombre: 'De todo un poco', descripcion: 'Jugaste los tres juegos.' },
  { id: 'racha-3', nombre: 'Tres días', descripcion: 'Jugaste tres días seguidos.' },
  { id: 'racha-7', nombre: 'Una semana', descripcion: 'Jugaste siete días seguidos.' },
  { id: 'sudoku-dificil', nombre: 'Sudoku difícil', descripcion: 'Terminaste un sudoku difícil.' },
];

const vacio = () => ({
  version: 1,
  hechos: {}, // { 'sudoku/facil': { '3': { segundos, pistas, fecha } } }
  tiempos: {}, // { 'sudoku/facil': [segundos, ...] } últimos 7
  dias: [], // días jugados 'AAAA-MM-DD'
  sellos: {}, // { id: fecha }
  enCurso: {}, // { juego: estado guardado por la pantalla }
  ajustes: { letra: 'grande', sonido: true },
});

export function hoy(fecha = new Date()) {
  const p = (n) => String(n).padStart(2, '0');
  return `${fecha.getFullYear()}-${p(fecha.getMonth() + 1)}-${p(fecha.getDate())}`;
}

function diaAnterior(dia) {
  const [a, m, d] = dia.split('-').map(Number);
  return hoy(new Date(a, m - 1, d - 1));
}

/** Minutos y segundos en palabras: «4 minutos», «1 minuto y 20 segundos». */
export function enPalabras(segundos) {
  const s = Math.round(segundos);
  const m = Math.floor(s / 60), r = s % 60;
  const min = m === 1 ? '1 minuto' : `${m} minutos`;
  const seg = r === 1 ? '1 segundo' : `${r} segundos`;
  if (!m) return seg;
  if (!r || m >= 10) return min;
  return `${min} y ${seg}`;
}

/**
 * almacen: algo con getItem/setItem (localStorage). Si falla (modo privado), el progreso vive solo en memoria.
 */
export function crearProgreso(almacen = globalThis.localStorage) {
  let d = vacio();
  try {
    const crudo = almacen && almacen.getItem(CLAVE);
    if (crudo) d = { ...vacio(), ...JSON.parse(crudo) };
  } catch { /* sin almacenamiento: seguimos en memoria */ }

  const guardar = () => { try { almacen && almacen.setItem(CLAVE, JSON.stringify(d)); } catch { /* nada */ } };

  const racha = (fecha = new Date()) => {
    const dias = new Set(d.dias);
    let dia = hoy(fecha);
    if (!dias.has(dia)) dia = diaAnterior(dia); // la racha no se pierde hasta que pase el día
    let n = 0;
    while (dias.has(dia)) { n++; dia = diaAnterior(dia); }
    return n;
  };

  return {
    datos: () => d,

    /** Niveles terminados de un juego y dificultad: { '1': {...}, '2': {...} } */
    hechos: (juego, dificultad = 'todos') => d.hechos[`${juego}/${dificultad}`] || {},

    /** El primer nivel sin terminar (empieza en 1). */
    siguiente(juego, dificultad = 'todos', total = Infinity) {
      const h = d.hechos[`${juego}/${dificultad}`] || {};
      for (let n = 1; n <= total; n++) if (!h[n]) return n;
      return null;
    },

    totalHechos: () => Object.values(d.hechos).reduce((s, h) => s + Object.keys(h).length, 0),

    racha,

    sellos: () => SELLOS.map((s) => ({ ...s, fecha: d.sellos[s.id] || null })),

    /**
     * Registra un nivel terminado. Devuelve { mensaje, detalle, sellosNuevos, racha }.
     * El mensaje compara solo con el promedio propio de las últimas 7 partidas de ese juego y dificultad.
     */
    registrar(juego, dificultad, nivel, { segundos, pistas = 0 }, fecha = new Date()) {
      const clave = `${juego}/${dificultad}`;
      const previos = d.tiempos[clave] || [];
      const promedio = previos.length ? previos.reduce((a, b) => a + b, 0) / previos.length : null;
      const yaHecho = !!(d.hechos[clave] && d.hechos[clave][nivel]);

      (d.hechos[clave] ||= {})[nivel] = { segundos: Math.round(segundos), pistas, fecha: hoy(fecha) };
      d.tiempos[clave] = [...previos, Math.round(segundos)].slice(-7);
      if (!d.dias.includes(hoy(fecha))) d.dias = [...d.dias, hoy(fecha)].slice(-60);

      let mensaje, detalle = `Lo terminaste en ${enPalabras(segundos)}.`;
      if (promedio === null) mensaje = '¡Muy bien!';
      else if (segundos < promedio * 0.95) { mensaje = '¡Más rápido que de costumbre!'; detalle += ` Tu promedio es de ${enPalabras(promedio)}.`; }
      else mensaje = yaHecho ? '¡Otra vez lo lograste!' : '¡Lo lograste!';
      if (!pistas) detalle += ' Sin pedir pistas.';

      // sellos
      const nuevos = [];
      const dar = (id) => { if (!d.sellos[id]) { d.sellos[id] = hoy(fecha); nuevos.push(SELLOS.find((s) => s.id === id)); } };
      const total = Object.values(d.hechos).reduce((s, h) => s + Object.keys(h).length, 0);
      if (total >= 1) dar('primero');
      if (total >= 5) dar('cinco');
      if (total >= 10) dar('diez');
      if (total >= 25) dar('veinticinco');
      if (!pistas) dar('sin-pistas');
      const jugados = new Set(Object.keys(d.hechos).map((k) => k.split('/')[0]));
      if (Object.keys(JUEGOS).every((j) => jugados.has(j))) dar('los-tres');
      const r = racha(fecha);
      if (r >= 3) dar('racha-3');
      if (r >= 7) dar('racha-7');
      if (juego === 'sudoku' && dificultad === 'dificil') dar('sudoku-dificil');

      delete d.enCurso[juego];
      guardar();
      return { mensaje, detalle, sellosNuevos: nuevos, racha: r };
    },

    /** Partida a medias: la pantalla guarda lo que necesite para retomarla. */
    guardarEnCurso(juego, estado) { d.enCurso[juego] = estado; guardar(); },
    enCurso: (juego) => d.enCurso[juego] || null,
    borrarEnCurso(juego) { delete d.enCurso[juego]; guardar(); },

    ajustes: () => ({ ...d.ajustes }),
    cambiarAjuste(nombre, valor) { d.ajustes[nombre] = valor; guardar(); },

    /** Empezar de cero (la pantalla debe pedir confirmación antes). */
    borrarTodo() { d = vacio(); guardar(); },
  };
}

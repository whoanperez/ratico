// Solitario de fichas con bandeja.
// Se tocan fichas libres (sin otra encima); pasan a la bandeja de abajo o de arriba.
// Cuando en la bandeja hay `iguales` fichas del mismo dibujo, se van.
// Si la bandeja se llena sin juntar, la partida se traba: se puede deshacer sin límite.
//
// Coordenadas en medias fichas: una ficha en (x, y) ocupa de x a x+2 y de y a y+2.
// `z` es la capa (0 = la de abajo). Así una ficha puede quedar montada a medias sobre otras.

export const CATALOGO = [
  { id: 'mango', nombre: 'Mango' },
  { id: 'banano', nombre: 'Banano' },
  { id: 'aguacate', nombre: 'Aguacate' },
  { id: 'fresa', nombre: 'Fresa' },
  { id: 'limon', nombre: 'Limón' },
  { id: 'uvas', nombre: 'Uvas' },
  { id: 'pina', nombre: 'Piña' },
  { id: 'sandia', nombre: 'Sandía' },
  { id: 'cafe', nombre: 'Taza de café' },
  { id: 'arepa', nombre: 'Arepa' },
  { id: 'sol', nombre: 'Sol' },
  { id: 'luna', nombre: 'Luna' },
  { id: 'flor', nombre: 'Flor' },
  { id: 'casa', nombre: 'Casa' },
  { id: 'llave', nombre: 'Llave' },
  { id: 'corazon', nombre: 'Corazón' },
  { id: 'estrella', nombre: 'Estrella' },
  { id: 'pajaro', nombre: 'Pájaro' },
  { id: 'mariposa', nombre: 'Mariposa' },
  { id: 'pez', nombre: 'Pez' },
  { id: 'gato', nombre: 'Gato' },
  { id: 'perro', nombre: 'Perro' },
  { id: 'sombrero', nombre: 'Sombrero' },
  { id: 'paraguas', nombre: 'Paraguas' },
];

const tapa = (a, b) => b.z > a.z && Math.abs(a.x - b.x) < 2 && Math.abs(a.y - b.y) < 2;

/** ¿La ficha f está libre? (ninguna ficha presente la tapa por encima) */
export function estaLibre(fichas, f) {
  return !fichas.some((o) => o !== f && tapa(f, o));
}

export const libres = (fichas) => fichas.filter((f) => estaLibre(fichas, f));

// ---------- Partida ----------

/** Crea el estado inicial a partir de un nivel de datos/solitario.json */
export function crearPartida(nivel) {
  return {
    nivel: nivel.nivel,
    bandeja: nivel.bandeja, // cuántos espacios tiene
    iguales: nivel.iguales, // cuántas iguales se juntan
    ancho: nivel.ancho, alto: nivel.alto,
    fichas: nivel.fichas.map((f) => ({ ...f })), // las que siguen en el tablero
    enBandeja: [], // fichas en la bandeja, en orden
    total: nivel.fichas.length,
    estado: 'jugando', // 'jugando' | 'trabada' | 'ganada'
  };
}

/**
 * Toca una ficha. No cambia `partida`: devuelve { partida, evento }.
 * evento: 'no-libre' | 'a-bandeja' | 'junto' | 'trabada' | 'ganada'
 */
export function tocar(partida, id) {
  if (partida.estado !== 'jugando') return { partida, evento: 'no-jugando' };
  const f = partida.fichas.find((o) => o.id === id);
  if (!f || !estaLibre(partida.fichas, f)) return { partida, evento: 'no-libre' };

  const fichas = partida.fichas.filter((o) => o !== f);
  // en la bandeja, la ficha se pone junto a las de su mismo dibujo
  const enBandeja = partida.enBandeja.slice();
  let pos = enBandeja.length;
  for (let i = enBandeja.length - 1; i >= 0; i--) if (enBandeja[i].tipo === f.tipo) { pos = i + 1; break; }
  enBandeja.splice(pos, 0, f);

  let evento = 'a-bandeja';
  let juntadas = [];
  const delTipo = enBandeja.filter((o) => o.tipo === f.tipo);
  if (delTipo.length >= partida.iguales) {
    juntadas = delTipo.slice(0, partida.iguales);
    for (const j of juntadas) enBandeja.splice(enBandeja.indexOf(j), 1);
    evento = 'junto';
  }

  let estado = 'jugando';
  if (fichas.length === 0 && enBandeja.length === 0) { estado = 'ganada'; evento = 'ganada'; }
  else if (enBandeja.length >= partida.bandeja) { estado = 'trabada'; evento = 'trabada'; }

  return { partida: { ...partida, fichas, enBandeja, estado }, evento, juntadas };
}

export const quedan = (partida) => partida.fichas.length + partida.enBandeja.length;

/**
 * Busca un camino que termine el tablero desde la partida actual.
 * Devuelve la lista de ids a tocar, [] si no hay salida, o null si no alcanzó a decidir.
 */
export function buscarCamino(partida, limite = 6000) {
  const todas = partida.fichas;
  const tapan = new Map(todas.map((f) => [f.id, todas.filter((o) => tapa(f, o)).map((o) => o.id)]));
  const porId = new Map(todas.map((f) => [f.id, f]));
  const vistos = new Set();
  let nodos = 0, agotado = false;
  const camino = [];

  const buscar = (presentes, bandeja) => {
    if (!presentes.size && !bandeja.length) return true;
    if (++nodos > limite) { agotado = true; return false; }
    const clave = [...presentes].sort().join(',') + '|' + bandeja.slice().sort().join(',');
    if (vistos.has(clave)) return false;
    vistos.add(clave);
    const sueltas = [...presentes].filter((id) => tapan.get(id).every((o) => !presentes.has(o))).map((id) => porId.get(id));
    const cuenta = (t) => bandeja.filter((b) => b === t).length;
    const libresDel = (t) => sueltas.filter((s) => s.tipo === t).length;
    // primero lo que completa la bandeja, luego parejas libres, luego lo que destapa más
    const orden = sueltas
      .map((s) => ({ s, p: cuenta(s.tipo) ? 3 : libresDel(s.tipo) >= partida.iguales ? 2 : 0 }))
      .sort((a, b) => b.p - a.p);
    for (const { s } of orden) {
      const nb = [...bandeja, s.tipo];
      let resto = nb;
      if (nb.filter((t) => t === s.tipo).length >= partida.iguales) {
        let quitar = partida.iguales;
        resto = nb.filter((t) => !(t === s.tipo && quitar-- > 0));
      } else if (nb.length >= partida.bandeja) continue; // se trabaría
      presentes.delete(s.id); camino.push(s.id);
      if (buscar(presentes, resto)) return true;
      presentes.add(s.id); camino.pop();
      if (agotado) return false;
    }
    return false;
  };

  const ok = buscar(new Set(todas.map((f) => f.id)), partida.enBandeja.map((f) => f.tipo));
  if (ok) return camino.slice();
  return agotado ? null : [];
}

/**
 * Pista: qué ficha conviene tocar. Devuelve { id, texto, deshacer } o null.
 * Si por ese camino ya no se puede terminar, devuelve { id: null, deshacer: true, texto }.
 * Para deshacer, la pantalla guarda la lista de partidas anteriores (no tiene límite).
 */
export function pista(partida) {
  if (partida.estado !== 'jugando') return null;
  const sueltas = libres(partida.fichas);
  if (!sueltas.length) return null;
  const espacio = partida.bandeja - partida.enBandeja.length;

  const camino = buscarCamino(partida);
  if (camino && camino.length) {
    const f = partida.fichas.find((o) => o.id === camino[0]);
    const enB = partida.enBandeja.some((o) => o.tipo === f.tipo);
    return { id: f.id, texto: enB ? 'Esta ficha completa la que tienes en la bandeja.' : 'Prueba con esta ficha.' };
  }
  if (camino && !camino.length) {
    return { id: null, deshacer: true, texto: 'Por este camino ya no se puede terminar. Toca «Deshacer» un par de veces y prueba otra ficha.' };
  }
  // no alcanzó a decidir: ayuda sencilla

  // 1. Completar algo que ya está en la bandeja
  for (const b of partida.enBandeja) {
    const enB = partida.enBandeja.filter((o) => o.tipo === b.tipo).length;
    const libresDelTipo = sueltas.filter((o) => o.tipo === b.tipo);
    if (libresDelTipo.length >= partida.iguales - enB && partida.iguales - enB <= espacio) {
      return { id: libresDelTipo[0].id, texto: 'Esta ficha completa la que tienes en la bandeja.' };
    }
  }
  // 2. Un grupo completo entre las fichas libres
  const porTipo = {};
  for (const s of sueltas) (porTipo[s.tipo] ||= []).push(s);
  for (const tipo in porTipo) {
    if (porTipo[tipo].length >= partida.iguales && partida.iguales <= espacio) {
      return { id: porTipo[tipo][0].id, texto: 'Esta ficha tiene su pareja libre en el tablero.' };
    }
  }
  // 3. La ficha que destapa más fichas
  let mejor = sueltas[0], destapa = -1;
  for (const s of sueltas) {
    const resto = partida.fichas.filter((o) => o !== s);
    const n = partida.fichas.filter((o) => o !== s && !estaLibre(partida.fichas, o) && estaLibre(resto, o)).length;
    if (n > destapa) { destapa = n; mejor = s; }
  }
  return { id: mejor.id, texto: espacio <= 1
    ? 'Cuidado: la bandeja está casi llena. Si no ves pareja, mejor deshacer.'
    : 'Esta ficha destapa otras que están debajo.' };
}

/** ¿Quedó sin salida aunque no esté llena? (ninguna ficha libre sirve y la bandeja no aguanta otra) */
export function sinSalida(partida) {
  if (partida.estado !== 'jugando') return partida.estado === 'trabada';
  const espacio = partida.bandeja - partida.enBandeja.length;
  if (espacio > 1) return false;
  return !libres(partida.fichas).some((s) => partida.enBandeja.filter((o) => o.tipo === s.tipo).length === partida.iguales - 1);
}

// ---------- Generar niveles (lo usan herramientas/generar_niveles.js y niveles.js) ----------

/** Cuántos niveles de fichas vienen hechos en datos/solitario.json. */
export const NIVELES_BASE = 30;

/**
 * Cómo es el tablero del nivel n. Del 1 al 30 va subiendo poco a poco.
 * Del 31 en adelante no se vuelve más y más difícil: repite, con tableros nuevos, la curva
 * de los niveles 11 a 30 (de mediano a difícil y vuelta a empezar), para que siempre haya
 * dónde jugar sin que se vuelva imposible.
 */
export function configuracion(n) {
  const m = n <= NIVELES_BASE ? n : 11 + ((n - NIVELES_BASE - 1) % 20);
  return {
    nivel: n,
    columnas: m <= 5 ? 3 : m <= 15 ? 4 : 5,
    filas: m <= 5 ? 4 : m <= 15 ? 5 : 6,
    capas: m <= 3 ? 1 : m <= 10 ? 2 : m <= 20 ? 3 : 4,
    densidad: Math.min(0.95, 0.75 + m * 0.007),
    tipos: Math.min(14, 3 + Math.floor(m / 2.5)),
    bandeja: m <= 10 ? 6 : m <= 20 ? 5 : 4, // más espacio al principio
    iguales: 2,
  };
}

/**
 * Arma la disposición: capa 0 en cuadrícula; las capas de arriba van corridas media ficha
 * (capas impares) o alineadas (pares) y solo donde tienen apoyo debajo.
 */
export function generarDisposicion(azar, { columnas, filas, capas, densidad }) {
  // Pirámide: la capa z se corre z medias fichas hacia adentro por cada lado.
  const pos = [];
  for (let z = 0; z < capas; z++) {
    for (let x = z; x + 2 <= columnas * 2 - z; x += 2) {
      for (let y = z; y + 2 <= filas * 2 - z; y += 2) {
        const p = { x, y, z };
        if (z > 0) {
          const apoyos = pos.filter((o) => o.z === z - 1 && Math.abs(o.x - x) < 2 && Math.abs(o.y - y) < 2).length;
          if (apoyos < 3) continue; // corrida media ficha: se apoya en hasta 4
        }
        if (azar.numero() < (z === 0 ? Math.max(densidad, 0.8) : densidad)) pos.push(p);
      }
    }
  }
  return pos;
}

/**
 * Pone dibujos de modo que el nivel siempre tenga solución:
 * se sacan fichas libres al azar y cada grupo de `iguales` fichas sacadas seguidas recibe el mismo dibujo.
 */
export function generarNivel(azar, { nivel, columnas, filas, capas, densidad, tipos, bandeja = 4, iguales = 2 }) {
  let pos = generarDisposicion(azar, { columnas, filas, capas, densidad });
  // la cantidad tiene que ser múltiplo de `iguales`: se quitan fichas de arriba
  while (pos.length % iguales) {
    const zMax = Math.max(...pos.map((p) => p.z));
    const arriba = pos.filter((p) => p.z === zMax);
    pos.splice(pos.indexOf(azar.elegir(arriba)), 1);
  }
  const fichas = pos.map((p, k) => ({ id: `f${k}`, ...p, tipo: null }));

  // orden de salida
  let presentes = fichas.slice();
  const orden = [];
  while (presentes.length) {
    const f = azar.elegir(libres(presentes));
    orden.push(f);
    presentes = presentes.filter((o) => o !== f);
  }
  // dibujos: todos los elegidos aparecen al menos una vez
  const elegidos = azar.barajar(CATALOGO.map((c) => c.id)).slice(0, tipos);
  const grupos = orden.length / iguales;
  let dibujos = [];
  while (dibujos.length < grupos) dibujos.push(...azar.barajar(elegidos));
  dibujos = azar.barajar(dibujos.slice(0, grupos));
  orden.forEach((f, k) => { f.tipo = dibujos[Math.floor(k / iguales)]; });

  const ancho = Math.max(...fichas.map((f) => f.x)) + 2;
  const alto = Math.max(...fichas.map((f) => f.y)) + 2;
  return { nivel, bandeja, iguales, ancho, alto, fichas, solucion: orden.map((f) => f.id) };
}

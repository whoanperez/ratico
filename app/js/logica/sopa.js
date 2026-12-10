// Sopa de letras. Se juega tocando la primera y la última letra de la palabra (sin arrastrar).
// En la cuadrícula las letras van sin tilde (la Ñ sí se queda), como en el cuadernillo del kiosco.

export const TEMAS = {
  'Frutas': ['Mango', 'Papaya', 'Guayaba', 'Lulo', 'Maracuyá', 'Banano', 'Fresa', 'Mora', 'Piña', 'Naranja', 'Mandarina', 'Uchuva', 'Pitaya', 'Guanábana', 'Curuba', 'Limón'],
  'Pájaros de Colombia': ['Cóndor', 'Tucán', 'Colibrí', 'Loro', 'Guacamaya', 'Garza', 'Paloma', 'Búho', 'Águila', 'Cardenal', 'Turpial', 'Perico', 'Gavilán', 'Pelícano'],
  'Ciudades de Colombia': ['Bogotá', 'Medellín', 'Cali', 'Pasto', 'Tunja', 'Neiva', 'Ibagué', 'Popayán', 'Pereira', 'Manizales', 'Armenia', 'Cúcuta', 'Montería', 'Leticia', 'Quibdó'],
  'En la cocina': ['Olla', 'Sartén', 'Cuchara', 'Tenedor', 'Cuchillo', 'Plato', 'Taza', 'Estufa', 'Nevera', 'Molinillo', 'Colador', 'Jarra', 'Vaso', 'Bandeja'],
  'Platos colombianos': ['Ajiaco', 'Arepa', 'Tamal', 'Sancocho', 'Buñuelo', 'Empanada', 'Changua', 'Lechona', 'Mazamorra', 'Pandebono', 'Arequipe', 'Natilla', 'Patacón', 'Cuajada'],
  'Oficios': ['Panadero', 'Sastre', 'Maestro', 'Médico', 'Carpintero', 'Pintor', 'Cartero', 'Bombero', 'Cocinero', 'Zapatero', 'Enfermera', 'Mecánico', 'Jardinero', 'Barbero'],
  'La casa': ['Sala', 'Comedor', 'Cocina', 'Patio', 'Ventana', 'Puerta', 'Techo', 'Escalera', 'Alcoba', 'Balcón', 'Jardín', 'Espejo', 'Lámpara', 'Baño'],
  'Flores': ['Rosa', 'Clavel', 'Orquídea', 'Girasol', 'Margarita', 'Lirio', 'Tulipán', 'Gardenia', 'Azucena', 'Hortensia', 'Violeta', 'Dalia', 'Heliconia', 'Jazmín'],
  'Música colombiana': ['Cumbia', 'Vallenato', 'Bambuco', 'Pasillo', 'Torbellino', 'Joropo', 'Porro', 'Guabina', 'Mapalé', 'Currulao', 'Acordeón', 'Tiple', 'Guitarra', 'Maracas'],
  'Animales del campo': ['Vaca', 'Caballo', 'Gallina', 'Cerdo', 'Oveja', 'Burro', 'Cabra', 'Pato', 'Gallo', 'Conejo', 'Ternero', 'Mula', 'Pavo', 'Ganso'],
};

// Palabras de más para las sopas nuevas que la app crea sola (del nivel 21 en adelante).
// Van aparte para no cambiar las 60 sopas base que ya están hechas en datos/sopa.json.
// Reglas: una sola palabra (sin espacios), de hasta 10 letras, conocida en Colombia.
export const MAS_PALABRAS = {
  'Frutas': ['Aguacate', 'Manzana', 'Pera', 'Uva', 'Sandía', 'Melón', 'Coco', 'Ciruela', 'Durazno', 'Granadilla', 'Zapote', 'Feijoa', 'Chontaduro', 'Borojó', 'Mamoncillo', 'Níspero', 'Corozo', 'Mamey'],
  'Pájaros de Colombia': ['Toche', 'Azulejo', 'Mirla', 'Copetón', 'Gallinazo', 'Golondrina', 'Canario', 'Gorrión', 'Halcón', 'Lechuza', 'Flamenco', 'Sinsonte', 'Tángara', 'Quetzal'],
  'Ciudades de Colombia': ['Cartagena', 'Valledupar', 'Sincelejo', 'Riohacha', 'Florencia', 'Yopal', 'Mocoa', 'Arauca', 'Mitú', 'Inírida', 'Tumaco', 'Girardot', 'Honda', 'Mompox', 'Sogamoso', 'Duitama', 'Zipaquirá', 'Buga', 'Tuluá', 'Palmira', 'Ocaña'],
  'En la cocina': ['Licuadora', 'Cucharón', 'Rallador', 'Paila', 'Caldero', 'Mantel', 'Servilleta', 'Pocillo', 'Termo', 'Horno', 'Fogón', 'Escurridor', 'Batidora', 'Embudo', 'Cafetera', 'Azucarera', 'Salero', 'Delantal'],
  'Platos colombianos': ['Mute', 'Fritanga', 'Chicharrón', 'Morcilla', 'Calentado', 'Almojábana', 'Envuelto', 'Bollo', 'Pandeyuca', 'Mondongo', 'Cazuela', 'Sudado', 'Viudo', 'Oblea', 'Merengón', 'Cocada', 'Bocadillo'],
  'Oficios': ['Albañil', 'Plomero', 'Abogado', 'Profesor', 'Costurera', 'Peluquero', 'Campesino', 'Pescador', 'Conductor', 'Vendedor', 'Policía', 'Músico', 'Herrero', 'Florista', 'Escritor', 'Fotógrafo', 'Cerrajero', 'Arriero', 'Tendero'],
  'La casa': ['Cuarto', 'Garaje', 'Terraza', 'Chimenea', 'Cortina', 'Alfombra', 'Mueble', 'Sofá', 'Cama', 'Armario', 'Lavadero', 'Zaguán', 'Corredor', 'Teja', 'Pared', 'Piso', 'Reja', 'Timbre', 'Llave', 'Cerradura'],
  'Flores': ['Geranio', 'Begonia', 'Anturio', 'Lavanda', 'Amapola', 'Crisantemo', 'Astromelia', 'Bugambilia', 'Camelia', 'Magnolia', 'Petunia', 'Gladiolo', 'Cartucho', 'Narciso', 'Azalea', 'Jacinto', 'Nardo'],
  'Música colombiana': ['Champeta', 'Salsa', 'Bolero', 'Merengue', 'Tambor', 'Gaita', 'Marimba', 'Guacharaca', 'Bandola', 'Requinto', 'Chirimía', 'Puya', 'Paseo', 'Serenata', 'Parranda', 'Carranga', 'Flauta', 'Llamador'],
  'Animales del campo': ['Toro', 'Becerro', 'Potro', 'Yegua', 'Cordero', 'Lechón', 'Pollito', 'Gato', 'Perro', 'Buey', 'Codorniz', 'Abeja', 'Chivo', 'Rana', 'Lombriz', 'Mariposa'],
};

/** Todas las palabras de un tema: las de las sopas base y las de más. */
export const palabrasDe = (tema) => [...TEMAS[tema], ...(MAS_PALABRAS[tema] || [])];

/** Mayúsculas sin tildes, pero con Ñ. */
export function normalizar(palabra) {
  return palabra
    .toUpperCase()
    .replace(/Ñ/g, '\u0001')
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .replace(/\u0001/g, 'Ñ')
    .replace(/[^A-ZÑ]/g, '');
}

export const DIRECCIONES = {
  facil: [[0, 1], [1, 0]], // derecha, abajo
  medio: [[0, 1], [1, 0], [1, 1]], // + diagonal hacia abajo
  dificil: [[0, 1], [1, 0], [1, 1], [-1, 1], [0, -1], [-1, 0], [-1, -1], [1, -1]], // todas, también al revés
};

export const TAMANOS = {
  facil: { lado: 8, palabras: 6 },
  medio: { lado: 9, palabras: 8 },
  dificil: { lado: 10, palabras: 10 },
};

// Letras de relleno con la frecuencia del español (para que no se noten raras).
const RELLENO = 'EEEEEEEEEEEEAAAAAAAAAAAOOOOOOOOOSSSSSSSRRRRRRNNNNNNNIIIIIILLLLLDDDDDTTTTCCCCUUUUMMMPPBBGVYQHFZJÑX';

/** Genera una sopa. Devuelve null si este intento no logró acomodar todas las palabras. */
export function intentarGenerar(azar, { tema, dificultad, palabras = TEMAS[tema] }) {
  const { lado, palabras: cuantas } = TAMANOS[dificultad];
  const dirs = DIRECCIONES[dificultad];
  const candidatas = azar.barajar(palabras)
    .filter((p) => normalizar(p).length <= lado)
    .slice(0, cuantas)
    .sort((a, b) => normalizar(b).length - normalizar(a).length);
  if (candidatas.length < cuantas) return null;

  const g = Array.from({ length: lado }, () => new Array(lado).fill(''));
  const puestas = [];
  for (const mostrar of candidatas) {
    const palabra = normalizar(mostrar);
    let puesta = null;
    for (let intento = 0; intento < 300 && !puesta; intento++) {
      const [df, dc] = azar.elegir(dirs);
      const f0 = azar.entero(lado), c0 = azar.entero(lado);
      const fFin = f0 + df * (palabra.length - 1), cFin = c0 + dc * (palabra.length - 1);
      if (fFin < 0 || fFin >= lado || cFin < 0 || cFin >= lado) continue;
      const celdas = [];
      let sirve = true;
      for (let k = 0; k < palabra.length; k++) {
        const f = f0 + df * k, c = c0 + dc * k;
        if (g[f][c] && g[f][c] !== palabra[k]) { sirve = false; break; }
        celdas.push([f, c]);
      }
      if (sirve) puesta = celdas;
    }
    if (!puesta) return null;
    puesta.forEach(([f, c], k) => { g[f][c] = palabra[k]; });
    puestas.push({ palabra, mostrar, celdas: puesta });
  }
  for (let f = 0; f < lado; f++) for (let c = 0; c < lado; c++) if (!g[f][c]) g[f][c] = azar.elegir([...RELLENO]);

  // que ninguna palabra aparezca dos veces por casualidad
  const sopa = { tema, dificultad, lado, filas: g.map((r) => r.join('')), palabras: puestas };
  for (const p of puestas) if (buscarTodas(sopa, p.palabra).length !== 1) return null;
  // la lista se muestra en orden alfabético
  sopa.palabras.sort((a, b) => a.palabra.localeCompare(b.palabra, 'es'));
  return sopa;
}

function buscarTodas(sopa, palabra) {
  const hallazgos = [];
  for (let f = 0; f < sopa.lado; f++) {
    for (let c = 0; c < sopa.lado; c++) {
      for (const [df, dc] of DIRECCIONES.dificil) {
        let k = 0;
        while (k < palabra.length) {
          const ff = f + df * k, cc = c + dc * k;
          if (ff < 0 || ff >= sopa.lado || cc < 0 || cc >= sopa.lado || sopa.filas[ff][cc] !== palabra[k]) break;
          k++;
        }
        if (k === palabra.length) hallazgos.push([f, c, df, dc]);
      }
    }
  }
  // un palíndromo se encuentra en los dos sentidos: cuenta como uno
  return palabra === [...palabra].reverse().join('') ? hallazgos.slice(0, Math.ceil(hallazgos.length / 2)) : hallazgos;
}

/** Celdas en línea recta de a a b ([fila, columna]); null si no están en línea. */
export function linea(a, b) {
  const df = Math.sign(b[0] - a[0]), dc = Math.sign(b[1] - a[1]);
  const lf = Math.abs(b[0] - a[0]), lc = Math.abs(b[1] - a[1]);
  if (lf && lc && lf !== lc) return null;
  const n = Math.max(lf, lc);
  return Array.from({ length: n + 1 }, (_, k) => [a[0] + df * k, a[1] + dc * k]);
}

/**
 * Comprueba la palabra entre la primera letra tocada (a) y la última (b).
 * `encontradas` es un Set con las palabras ya halladas.
 * Devuelve la palabra (objeto de sopa.palabras) o null.
 */
export function comprobar(sopa, a, b, encontradas = new Set()) {
  const celdas = linea(a, b);
  if (!celdas || celdas.length < 2) return null;
  const clave = (cs) => cs.map(([f, c]) => `${f},${c}`).join('|');
  const ida = clave(celdas), vuelta = clave(celdas.slice().reverse());
  return sopa.palabras.find((p) => !encontradas.has(p.palabra) && (clave(p.celdas) === ida || clave(p.celdas) === vuelta)) || null;
}

/** Pista: la primera letra de una palabra que falta. Devuelve { palabra, celda, texto }. */
export function pista(sopa, encontradas = new Set()) {
  const falta = sopa.palabras.find((p) => !encontradas.has(p.palabra));
  if (!falta) return null;
  return { palabra: falta, celda: falta.celdas[0], texto: `«${falta.mostrar}» empieza en la letra que se ilumina.` };
}

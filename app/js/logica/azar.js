// Azar con semilla: el mismo número de nivel da siempre el mismo tablero.

export function crearAzar(semilla) {
  let a = semilla >>> 0;
  const siguiente = () => {
    // mulberry32
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  return {
    numero: siguiente,
    entero: (n) => Math.floor(siguiente() * n),
    barajar(lista) {
      const l = lista.slice();
      for (let i = l.length - 1; i > 0; i--) {
        const j = Math.floor(siguiente() * (i + 1));
        [l[i], l[j]] = [l[j], l[i]];
      }
      return l;
    },
    elegir: (lista) => lista[Math.floor(siguiente() * lista.length)],
  };
}

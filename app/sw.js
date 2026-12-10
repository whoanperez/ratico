// Ratico: servicio que guarda la app en el celular para que abra sin internet.
// No habla con ningún otro servidor: solo guarda los archivos de la propia app.
//
// Cómo se actualiza: siempre responde con lo guardado (abre al instante y sin internet)
// y, si hay conexión, trae por detrás la versión nueva para la próxima vez que se abra.

const CACHE = 'matatiempo-v6';

const ARCHIVOS = [
  './',
  'index.html',
  'manifest.json',
  'css/estilo.css',
  'letras/atkinson-next.woff2',
  'letras/fraunces-soft.woff2',
  'letras/fraunces-soft-italica.woff2',
  'js/app.js',
  'js/util.js',
  'js/sonido.js',
  'js/fichas.js',
  'js/pantallas/menus.js',
  'js/pantallas/sudoku.js',
  'js/pantallas/solitario.js',
  'js/pantallas/sopa.js',
  'js/logica/sudoku.js',
  'js/logica/solitario.js',
  'js/logica/sopa.js',
  'js/logica/progreso.js',
  'js/logica/azar.js',
  'js/logica/semilla.js',
  'js/logica/niveles.js',
  'datos/sudoku.json',
  'datos/solitario.json',
  'datos/sopa.json',
  'iconos/icono-192.png',
  'iconos/icono-512.png',
  'iconos/icono-maskable-192.png',
  'iconos/icono-maskable-512.png',
];

self.addEventListener('install', (evento) => {
  evento.waitUntil(
    caches.open(CACHE)
      .then((cache) => cache.addAll(ARCHIVOS.map((ruta) => new Request(ruta, { cache: 'reload' }))))
      .then(() => self.skipWaiting()),
  );
});

self.addEventListener('activate', (evento) => {
  evento.waitUntil(
    caches.keys()
      .then((nombres) => Promise.all(nombres.filter((n) => n.startsWith('matatiempo-') && n !== CACHE).map((n) => caches.delete(n))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener('fetch', (evento) => {
  const pedido = evento.request;
  const url = new URL(pedido.url);
  // Solo archivos de la propia app. Cualquier otra cosa no se toca (y la app no pide nada más).
  if (pedido.method !== 'GET' || url.origin !== self.location.origin) return;

  evento.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const guardado = await cache.match(pedido, { ignoreSearch: true });
    const deLaRed = fetch(pedido, { cache: 'no-cache' })
      .then((respuesta) => {
        if (respuesta && respuesta.ok) cache.put(pedido, respuesta.clone());
        return respuesta;
      })
      .catch(() => null);
    if (guardado) { evento.waitUntil(deLaRed); return guardado; }
    const respuesta = await deLaRed;
    if (respuesta) return respuesta;
    // sin internet y sin copia: para una navegación, la página principal
    if (pedido.mode === 'navigate') {
      const inicio = await cache.match('index.html');
      if (inicio) return inicio;
    }
    return new Response('Sin conexión', { status: 503, headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
  })());
});

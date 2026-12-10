# Página web de Ratico

Página de la app (inicio, ayuda y política de privacidad). Hecha el 17 nov 2026. **No está publicada**: se sube a Vercel solo cuando Juan lo apruebe.

- `publico/` — **lo único que se publica**: `index.html`, `ayuda/`, `privacidad/`, `estilo.css`, `img/` y `letras/`. Sin programas, sin cookies y sin pedir nada a otros servidores.
- `datos.json` — **el único lugar donde se cambian los marcadores**: `correo`, `enlace_google_play` y `fecha_politica`. Vacíos, la página muestra «[correo de Ratico]», «Muy pronto en Google Play» y «[fecha de publicación]».
- **Sin aportes** (20 nov 2026, decisión de Juan: Ratico es gratis del todo). Se quitaron la sección «¿Quiere apoyar a Ratico?» del inicio, su pregunta en la ayuda, sus estilos, `enlace_paypal` y su manejo en `armar.py`. Las capturas viejas de la sección siguen en `vista/aportes/`, solo como historia.
- `fuente/inicio.html` y `fuente/ayuda.html` — los textos de esas dos páginas.
- La política sale de `../tienda/POLITICA_PRIVACIDAD.md`, tal cual (la nota de trabajo en cursiva del comienzo no se publica).
- `armar.py` — vuelve a armar las tres páginas. Desde `Ratico/`: `python sitio/armar.py`. Al final dice qué marcadores quedan. Los HTML de `publico/` no se editan a mano: se cambian la fuente o los datos y se vuelve a armar.
- `preparar_imagenes.py` — copia y reduce las capturas de la app a `publico/img/`.
- `revisar.py` — 118 pruebas con celular, computador y celular angosto; deja capturas en `capturas/`. Necesita la página servida: `python -m http.server 8183 --bind 127.0.0.1 --directory sitio/publico`.

Las rutas son carpetas (`/privacidad/`, `/ayuda/`), así que no hace falta `vercel.json`. En Vercel, la carpeta que se sube es `sitio/publico`.

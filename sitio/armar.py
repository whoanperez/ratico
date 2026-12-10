"""Arma las páginas de Ratico en sitio/publico/ a partir de:
  - sitio/datos.json                   → correo, enlace de Google Play, fecha de la política
  - sitio/fuente/inicio.html, ayuda.html → el contenido de cada página
  - tienda/POLITICA_PRIVACIDAD.md      → el texto de la política (se toma tal cual)
  - app/js/fichas.js y menus.js        → los dibujos de las fichas y el pocillo (solo se leen)

Uso, desde la carpeta Ratico:  python sitio/armar.py
No instala nada, no sube nada. Lo publicado queda como páginas sueltas, sin programas.
"""
import html
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parent
PUBLICO = AQUI / 'publico'
DATOS = json.loads((AQUI / 'datos.json').read_text(encoding='utf-8'))

CORREO = DATOS.get('correo', '').strip()
ENLACE_TIENDA = DATOS.get('enlace_google_play', '').strip()
FECHA_POLITICA = DATOS.get('fecha_politica', '').strip()
PUBLICA = DATOS.get('publica', 'whoanperez')
ANIO = DATOS.get('anio', '2026')

MARCADOR_CORREO = '[correo de Ratico]'


# ---------- dibujos que vienen de la app ----------

def leer_fichas():
    js = (PROYECTO / 'app' / 'js' / 'fichas.js').read_text(encoding='utf-8')
    trazo = re.search(r"const T = '([^']+)'", js).group(1)
    partes = {n: re.search(rf"const {n} = '([^']+)'", js).group(1) for n in ('BRILLO', 'SOMBRA', 'FINO')}
    cuerpo = js[js.index('const DIBUJOS'):js.index('export function')]
    fichas = {}
    for nombre, dibujo in re.findall(r'(\w+): `(.*?)`', cuerpo, flags=re.S):
        for n, v in partes.items():
            dibujo = dibujo.replace('${' + n + '}', v)
        dibujo = re.sub(r'\s*\n\s*', '', dibujo)
        fichas[nombre] = (f'<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false"><g fill="none" stroke="{trazo}" '
                          f'stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round">{dibujo}</g></svg>')
    return fichas


def leer_pocillo():
    js = (PROYECTO / 'app' / 'js' / 'pantallas' / 'menus.js').read_text(encoding='utf-8')
    svg = re.search(r'const POCILLO = `(.*?)`', js, flags=re.S).group(1)
    return re.sub(r'\s*\n\s*', '', svg).replace('<svg ', '<svg aria-hidden="true" focusable="false" ', 1)


FICHAS = leer_fichas()
POCILLO = leer_pocillo()


# ---------- piezas que dependen de datos.json ----------

def boton_tienda():
    if ENLACE_TIENDA:
        return (f'<a class="boton principal grande" href="{html.escape(ENLACE_TIENDA, quote=True)}" rel="noopener noreferrer">'
                'Conseguir Ratico en Google Play</a>')
    return ('<span class="muy-pronto"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="#1D2440" '
            'stroke-width="2.2" stroke-linejoin="round"><path d="M7 4.5v15l12-7.5z" fill="#FFFDF8"/></svg>'
            '<span>Muy pronto en Google&nbsp;Play</span></span>')


def bloque_correo():
    if CORREO:
        c = html.escape(CORREO, quote=True)
        return (f'<div class="correo"><span class="correo-texto">{c}</span>'
                f'<a class="boton" href="mailto:{c}">Escribir un correo</a></div>')
    return f'<div class="correo"><span class="correo-texto falta">{MARCADOR_CORREO}</span></div>'


# ---------- la política: de texto con marcas a página ----------

def en_linea(texto):
    t = html.escape(texto, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(https?://[^\s<)]+)', r'<a href="\1" rel="noopener noreferrer">\1</a>', t)

    def corchete(m):
        dentro = m.group(1).lower()
        if 'fecha' in dentro and FECHA_POLITICA:
            return html.escape(FECHA_POLITICA)
        if 'correo' in dentro and CORREO:
            c = html.escape(CORREO, quote=True)
            return f'<a href="mailto:{c}">{c}</a>'
        return f'<mark class="falta">[{m.group(1)}]</mark>'
    return re.sub(r'\[([^\]]+)\]', corchete, t)


def politica_a_html():
    md = (PROYECTO / 'tienda' / 'POLITICA_PRIVACIDAD.md').read_text(encoding='utf-8')
    titulo, partes, lista, parrafo = 'Política de privacidad de Ratico', [], [], []

    def cerrar():
        if lista:
            partes.append('<ul>' + ''.join(f'<li><span>{en_linea(x)}</span></li>' for x in lista) + '</ul>')
            lista.clear()
        if parrafo:
            texto = ' '.join(parrafo)
            parrafo.clear()
            if re.fullmatch(r'\[[^\]]*correo[^\]]*\]', texto.strip(), flags=re.I):
                partes.append(bloque_correo())
            elif texto.startswith('**Última actualización'):
                partes.append(f'<p class="fecha">{en_linea(texto)}</p>')
            elif texto.startswith('Esta política es corta'):
                partes.append(f'<p class="destacado">{en_linea(texto)}</p>')
            else:
                partes.append(f'<p>{en_linea(texto)}</p>')

    for linea in md.splitlines():
        s = linea.strip()
        if not s or s == '---':
            cerrar()
        elif s.startswith('# '):
            cerrar(); titulo = s[2:].strip()
        elif s.startswith('## '):
            cerrar(); partes.append(f'<h2>{en_linea(s[3:].strip())}</h2>')
        elif s.startswith('- '):
            if parrafo:
                cerrar()
            lista.append(s[2:].strip())
        elif re.fullmatch(r'\*[^*].*[^*]\*', s) and not parrafo:
            cerrar()   # nota de trabajo en cursiva (no es parte de la política): no se publica
        else:
            if lista:
                cerrar()
            parrafo.append(s)
    cerrar()
    cuerpo = '\n      '.join(partes)
    return f'''<section class="titular">
  <div class="ancho">
    <h1>{html.escape(titulo)}</h1>
  </div>
</section>
<div class="ancho">
  <article class="hoja">
    <div class="politica">
      {cuerpo}
    </div>
  </article>
</div>
'''


# ---------- el molde común: cabecera y pie ----------

MOLDE = '''<!doctype html>
<html lang="es-CO">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{descripcion}">
<meta name="theme-color" content="#EFE4D0">
<meta name="referrer" content="no-referrer">
<link rel="icon" type="image/png" href="{R}img/icono-192.png">
<link rel="apple-touch-icon" href="{R}img/icono-192.png">
<link rel="preload" href="{R}letras/atkinson-next.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{R}letras/fraunces-soft.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{R}estilo.css">
</head>
<body>
<a class="saltar" href="#contenido">Ir al contenido</a>
<header class="cabecera">
  <div class="ancho">
    <a class="marca" href="{R}"{marca_actual}><img src="{R}img/icono-192.png" width="50" height="50" alt=""><span>Ratico</span></a>
    <nav class="menu" aria-label="Páginas">
      <a href="{R}"{a_inicio}>Inicio</a>
      <a href="{R}ayuda/"{a_ayuda}>Ayuda</a>
      <a href="{R}privacidad/"{a_privacidad}>Privacidad</a>
    </nav>
  </div>
</header>
<main id="contenido">
{cuerpo}
</main>
<footer class="pie">
  <div class="ancho">
    <p class="pie-firma"><strong>Ratico</strong><span>Hecho en Colombia por {publica} · {anio}</span><span>Sin publicidad. Sin datos. Sin cobros escondidos.</span></p>
    <nav aria-label="Enlaces del pie">
      <a href="{R}privacidad/">Política de privacidad</a>
      <a href="{R}ayuda/">Ayuda</a>
      <a href="{R}ayuda/#contacto">Contacto</a>
    </nav>
    <p class="pie-letras">Esta página no usa cookies ni programas de medición. Las letras son Atkinson Hyperlegible Next y Fraunces, de licencia libre (<a href="{R}letras/LICENCIA-Atkinson.txt">licencia de Atkinson</a>, <a href="{R}letras/LICENCIA-Fraunces.txt">licencia de Fraunces</a>).</p>
  </div>
</footer>
</body>
</html>
'''

PAGINAS = [
    # (archivo de salida, raíz relativa, cuál es, título, descripción, de dónde sale el cuerpo)
    ('index.html', './', 'inicio', 'Ratico: un ratico de juegos, sin anuncios',
     'Sudoku, solitario de fichas y sopa de letras para jugar con calma. Sin publicidad, sin datos y sin cobros escondidos. Con letra grande.',
     'inicio.html'),
    ('ayuda/index.html', '../', 'ayuda', 'Ayuda · Ratico',
     'Cómo instalar Ratico, cómo agrandar la letra, cómo se juega cada juego y las preguntas frecuentes.',
     'ayuda.html'),
    ('privacidad/index.html', '../', 'privacidad', 'Política de privacidad · Ratico',
     'Ratico no recoge, no guarda en ningún servidor y no comparte información personal de quien juega.',
     None),
]


def armar():
    pendientes = []
    for salida, raiz, cual, titulo, descripcion, fuente in PAGINAS:
        cuerpo = (AQUI / 'fuente' / fuente).read_text(encoding='utf-8') if fuente else politica_a_html()
        cuerpo = cuerpo.replace('{{TIENDA}}', boton_tienda()).replace('{{CORREO}}', bloque_correo()).replace('{{POCILLO}}', POCILLO)
        cuerpo = re.sub(r'\{\{F:(\w+)\}\}', lambda m: FICHAS[m.group(1)], cuerpo)
        cuerpo = cuerpo.replace('{{R}}', raiz)
        actual = ' aria-current="page"'
        pagina = MOLDE.format(
            titulo=html.escape(titulo), descripcion=html.escape(descripcion, quote=True), R=raiz, cuerpo=cuerpo.rstrip(),
            marca_actual='', a_inicio=actual if cual == 'inicio' else '', a_ayuda=actual if cual == 'ayuda' else '',
            a_privacidad=actual if cual == 'privacidad' else '', publica=html.escape(PUBLICA), anio=html.escape(ANIO))
        if '{{' in pagina:
            sys.exit(f'Quedó una marca sin resolver en {salida}')
        destino = PUBLICO / salida
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina, encoding='utf-8', newline='\n')
        for m in sorted(set(re.findall(r'class="[^"]*falta[^"]*">(\[[^\]]+\])', pagina))):
            pendientes.append(f'{salida}: {m}')
        print('listo', salida)
    if not ENLACE_TIENDA:
        pendientes.append('todas: el botón dice «Muy pronto en Google Play» (falta enlace_google_play en datos.json)')
    print('\nMarcadores que quedan por cambiar:' if pendientes else '\nNo quedan marcadores.')
    for p in pendientes:
        print('  -', p)


if __name__ == '__main__':
    armar()

"""Copia las capturas escogidas de la app a sitio/publico/img, reducidas y en WebP.
Se corre una sola vez (o cuando cambien las capturas): python sitio/preparar_imagenes.py"""
from pathlib import Path
from PIL import Image

AQUI = Path(__file__).resolve().parent
CAPTURAS = AQUI.parent / 'herramientas' / 'pruebas' / 'capturas'
SALIDA = AQUI / 'publico' / 'img'

# (archivo de origen, nombre en la página, ancho final, recorte de alto en proporción de celular)
ESCOGIDAS = [
    ('01-inicio.png', 'inicio', 640, False),
    ('04-sudoku-pista.png', 'sudoku', 640, False),
    ('09-solitario-a-medias.png', 'solitario', 640, False),
    ('14-sopa-a-medias.png', 'sopa', 640, False),
    ('19-sellos.png', 'sellos', 640, True),
    ('20-ajustes.png', 'ajustes', 640, True),
    ('tablet/acostada-tablet-solitario-nivel-20-a-medias.png', 'tablet-solitario', 1500, False),
]

for origen, nombre, ancho, recortar in ESCOGIDAS:
    im = Image.open(CAPTURAS / origen).convert('RGB')
    if recortar:  # las capturas largas se cortan al alto de un celular (1082 × 2202)
        im = im.crop((0, 0, im.width, round(im.width * 2202 / 1082)))
    im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
    destino = SALIDA / f'{nombre}.webp'
    im.save(destino, 'WEBP', quality=82, method=6)
    print(f'{nombre}.webp  {im.width}x{im.height}  {destino.stat().st_size // 1024} KB')

icono = Image.open(AQUI.parent / 'app' / 'iconos' / 'icono-192.png')
icono.save(SALIDA / 'icono-192.png', optimize=True)
print('icono-192.png', (SALIDA / 'icono-192.png').stat().st_size // 1024, 'KB')

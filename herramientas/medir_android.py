"""Mide las pantallas de Ratico dentro de la app de verdad, en el emulador de Android.

Sirve para ver lo que las pruebas del navegador no ven: las franjas de Android (el reloj arriba
y la barra de gestos abajo) y si alguna pantalla sobra y obliga a rodar.

Antes: el emulador prendido y la app abierta (la versión de prueba deja revisar su página).
Uso, desde la carpeta Ratico:

    python herramientas/medir_android.py inicio sudoku:facil:31 sopa:facil:21 solitario:20
    python herramientas/medir_android.py --acostado solitario:20
    python herramientas/medir_android.py --css app/css/estilo.css sudoku:facil:31

- Las rutas van con «:» en vez de «/» (la terminal de Git Bash daña las que empiezan con «#/»).
  «inicio» es la portada.
- --acostado gira el emulador mientras mide y lo deja parado al final.
- --css cambia, solo en memoria, la hoja de estilo de la app por la del archivo dado. Así se
  prueba un arreglo de diseño en el celular sin compilar. Al cerrar la app vuelve la de siempre.
- --foto CARPETA guarda una captura de cada ruta.

Cada línea dice el tamaño de la pantalla, las franjas (en píxeles de la página) y cuánto sobra
hacia abajo (0 = cabe sin rodar).
"""
import argparse, json, os, subprocess, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

ADB = str(Path(os.environ.get('LOCALAPPDATA', '')) / 'Android' / 'Sdk' / 'platform-tools' / 'adb.exe')
PAQUETE = 'com.whoanperez.juegos'
PUERTO = 9333

MEDIR = r"""
() => {
  const d = document.createElement('div');
  d.style.cssText = 'position:fixed;top:env(safe-area-inset-top,0px);bottom:env(safe-area-inset-bottom,0px);left:env(safe-area-inset-left,0px);right:env(safe-area-inset-right,0px);visibility:hidden';
  document.body.appendChild(d);
  const r = d.getBoundingClientRect(); d.remove();
  const alto = document.documentElement.scrollHeight;
  return {
    ruta: location.hash, ancho: innerWidth, altoPantalla: innerHeight,
    franjas: { arriba: Math.round(r.top), abajo: Math.round(innerHeight - r.bottom), izquierda: Math.round(r.left), derecha: Math.round(innerWidth - r.right) },
    sobra: alto - innerHeight,
  };
}
"""

CAMBIAR_CSS = r"""
(texto) => {
  const viejo = document.querySelector('link[rel="stylesheet"][href*="estilo.css"]') || document.getElementById('estilo-de-prueba');
  const nuevo = document.createElement('style');
  nuevo.id = 'estilo-de-prueba';
  nuevo.textContent = texto;
  viejo.replaceWith(nuevo);
}
"""


def adb(*args):
    return subprocess.run([ADB, *args], capture_output=True, text=True).stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rutas', nargs='*', default=['inicio'])
    ap.add_argument('--acostado', action='store_true')
    ap.add_argument('--css')
    ap.add_argument('--foto')
    a = ap.parse_args()

    pid = adb('shell', 'pidof', PAQUETE)
    if not pid:
        adb('shell', 'am', 'start', '-n', f'{PAQUETE}/.MainActivity')
        time.sleep(6)
        pid = adb('shell', 'pidof', PAQUETE)
    if not pid:
        sys.exit('No encontré la app abierta en el emulador.')
    adb('forward', f'tcp:{PUERTO}', f'localabstract:webview_devtools_remote_{pid}')

    if a.acostado:
        adb('shell', 'settings', 'put', 'system', 'accelerometer_rotation', '0')
        adb('shell', 'settings', 'put', 'system', 'user_rotation', '1')
        time.sleep(3)
    try:
        with sync_playwright() as p:
            pg = p.chromium.connect_over_cdp(f'http://127.0.0.1:{PUERTO}').contexts[0].pages[0]
            if a.css:
                pg.evaluate(CAMBIAR_CSS, Path(a.css).read_text(encoding='utf-8'))
            for ruta in a.rutas:
                hash_ = '#/' + ('' if ruta == 'inicio' else ruta.replace(':', '/'))
                pg.evaluate("(r) => { history.pushState({ n: 1 }, '', r); dispatchEvent(new PopStateEvent('popstate', { state: { n: 1 } })); }", hash_)
                time.sleep(2)
                print(json.dumps(pg.evaluate(MEDIR), ensure_ascii=False))
                if a.foto:
                    Path(a.foto).mkdir(parents=True, exist_ok=True)
                    nombre = ('acostado-' if a.acostado else '') + ruta.replace(':', '-') + '.png'
                    with open(Path(a.foto) / nombre, 'wb') as f:
                        f.write(subprocess.run([ADB, 'exec-out', 'screencap', '-p'], capture_output=True).stdout)
    finally:
        if a.acostado:
            adb('shell', 'settings', 'put', 'system', 'user_rotation', '0')


if __name__ == '__main__':
    main()

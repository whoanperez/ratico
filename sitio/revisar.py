"""Revisa la página de Ratico ya armada. Necesita sitio/publico servido en el puerto 8183:
  python -m http.server 8183 --bind 127.0.0.1 --directory sitio/publico
  python sitio/revisar.py
Mira, en celular (Pixel 7) y en computador (1440×900): que nada se salga de la pantalla, que no haya
errores, que no se pida nada a otro servidor, que la letra no baje de 20 px y que los enlaces internos respondan.
Deja capturas en sitio/capturas/."""
import os
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse
from playwright.sync_api import sync_playwright

BASE = os.environ.get('RATICO_SITIO', 'http://127.0.0.1:8183/')
CAPTURAS = Path(__file__).resolve().parent / 'capturas'
CAPTURAS.mkdir(exist_ok=True)
PAGINAS = {'inicio': '', 'ayuda': 'ayuda/', 'privacidad': 'privacidad/'}
fallas, hechas = [], 0


def prueba(ok, texto):
    global hechas
    hechas += 1
    if not ok:
        fallas.append(texto)
        print('  FALLA:', texto)


with sync_playwright() as p:
    nav = p.chromium.launch()
    vistas = {
        'celular': dict(p.devices['Pixel 7']),
        'computador': dict(viewport={'width': 1440, 'height': 900}),
        'angosto': dict(viewport={'width': 360, 'height': 640}, device_scale_factor=2),
    }
    enlaces = set()
    for vista, opciones in vistas.items():
        ctx = nav.new_context(**opciones)
        for nombre, ruta in PAGINAS.items():
            pag = ctx.new_page()
            errores, fuera, malas = [], [], []
            pag.on('console', lambda m: errores.append(m.text) if m.type in ('error', 'warning') else None)
            pag.on('pageerror', lambda e: errores.append(str(e)))
            pag.on('request', lambda r: fuera.append(r.url) if urlparse(r.url).netloc != urlparse(BASE).netloc and not r.url.startswith('data:') else None)
            pag.on('response', lambda r: malas.append(f'{r.status} {r.url}') if r.status >= 400 else None)
            resp = pag.goto(BASE + ruta, wait_until='networkidle')
            pag.evaluate('document.fonts.ready')
            quien = f'{nombre} en {vista}'
            prueba(resp.status == 200, f'{quien}: no abre ({resp.status})')
            prueba(not errores, f'{quien}: errores de consola {errores}')
            prueba(not fuera, f'{quien}: pide cosas a otro servidor {fuera}')
            prueba(not malas, f'{quien}: archivos que no responden {malas}')
            ancho = pag.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
            prueba(ancho[0] <= ancho[1], f'{quien}: se sale de la pantalla ({ancho[0]} > {ancho[1]})')
            salidos = pag.evaluate('''() => [...document.querySelectorAll('main *, header *, footer *')].filter(e => {
                const r = e.getBoundingClientRect(); return r.width > 0 && (r.right > innerWidth + 1 || r.left < -1);
            }).map(e => e.tagName + '.' + e.className).slice(0, 6)''')
            prueba(not salidos, f'{quien}: piezas que se salen por un lado {salidos}')
            chicas = pag.evaluate('''() => { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); const m = new Set();
                while (w.nextNode()) { const e = w.currentNode.parentElement; if (!w.currentNode.textContent.trim() || e.closest('[aria-hidden=true], .oculto')) continue;
                  const t = parseFloat(getComputedStyle(e).fontSize); if (t < 20) m.add(e.tagName + '.' + e.className + ' ' + t + 'px'); }
                return [...m]; }''')
            prueba(not chicas, f'{quien}: letra de menos de 20 px en {chicas}')
            rotas = pag.evaluate('[...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src)')
            pag.evaluate('document.querySelectorAll("img[loading=lazy]").forEach(i => i.loading = "eager")')
            pag.wait_for_load_state('networkidle')
            pag.wait_for_function('[...document.images].every(i => i.complete)')
            rotas = pag.evaluate('[...document.images].filter(i => !i.naturalWidth).map(i => i.src)')
            prueba(not rotas, f'{quien}: imágenes que no cargan {rotas}')
            letras = pag.evaluate('[document.fonts.check("700 20px \\"Atkinson Next\\"", "a"), document.fonts.check("700 20px Fraunces")]')
            prueba(all(letras), f'{quien}: no cargaron las letras {letras}')
            prueba(pag.evaluate('document.cookie') == '', f'{quien}: dejó cookies')
            prueba(pag.locator('script').count() == 0, f'{quien}: tiene programas (script)')
            for h in pag.eval_on_selector_all('a[href]', 'a => a.map(x => x.getAttribute("href"))'):
                if not h.startswith(('mailto:', 'http://', 'https://')):
                    enlaces.add(urljoin(BASE + ruta, h))
            pag.screenshot(path=str(CAPTURAS / f'{nombre}-{vista}.png'), full_page=True)
            pag.close()
        prueba(not ctx.cookies(), f'{vista}: quedaron cookies')
        ctx.close()

    # enlaces internos: que respondan y que el ancla exista
    ctx = nav.new_context()
    pag = ctx.new_page()
    for e in sorted(enlaces):
        estado = ctx.request.get(e.split('#')[0]).status
        pag.goto('about:blank'); pag.goto(e)
        ancla = urlparse(e).fragment
        ok = estado == 200 and (not ancla or pag.locator(f'#{ancla}').count() == 1)
        prueba(ok, f'enlace interno que no responde: {e}')
    # la ruta de privacidad abre sola, con y sin la barra del final
    for ruta in ('privacidad/', 'privacidad/index.html'):
        r = pag.goto(BASE + ruta)
        prueba(r.status == 200 and 'Política de privacidad' in pag.title() and 'no recoge' in pag.inner_text('main'), f'{ruta} no abre sola')
    # sin movimiento
    ctx2 = nav.new_context(reduced_motion='reduce')
    pag2 = ctx2.new_page(); pag2.goto(BASE)
    prueba(pag2.evaluate('getComputedStyle(document.querySelector(".boton, .muy-pronto")).transitionDuration') in ('0s', ''), 'con «reducir movimiento» siguen las transiciones')
    nav.close()

print(f'\n{hechas - len(fallas)} de {hechas} pruebas bien. Enlaces internos revisados: {len(enlaces)}.')
sys.exit(1 if fallas else 0)

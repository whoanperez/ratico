"""Dibuja los íconos de Ratico: una ficha de marfil con la R, sobre el tapete verde.

Antes hay que servir la app (para que tome la letra Fraunces):
  python -m http.server 8180 --bind 127.0.0.1 --directory "<ruta>/Ratico/app"
Luego, desde la carpeta Ratico:
  python herramientas/hacer_iconos.py
Deja en app/iconos/ los cuatro PNG: 192 y 512, normales y «maskable» (a sangre, con la ficha más chica).
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8180/"
SALIDA = Path(__file__).resolve().parent.parent / "app" / "iconos"

RUIDO = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='f'%3E"
         "%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' seed='4'/%3E"
         "%3CfeColorMatrix values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .5 0'/%3E%3C/filter%3E"
         "%3Crect width='140' height='140' filter='url(%23f)' opacity='.22'/%3E%3C/svg%3E")


def pagina(lado: int, a_sangre: bool) -> str:
    ficha = 0.50 if a_sangre else 0.60   # ancho de la ficha respecto al ícono
    radio = 0 if a_sangre else 0.22
    return f"""<!doctype html><meta charset="utf-8"><style>
@font-face {{ font-family: Fraunces; src: url('{BASE}letras/fraunces-soft.woff2'); font-weight: 100 900; }}
html, body {{ margin: 0; background: transparent; }}
.icono {{ width: {lado}px; height: {lado}px; display: grid; place-items: center; overflow: hidden;
  border-radius: {lado * radio}px;
  background: url("{RUIDO}"), radial-gradient(circle at 50% 34%, #3F8A69, #2E6E52 58%, #215340);
  box-shadow: inset 0 0 {lado * .08}px rgba(0,0,0,.35); }}
.ficha {{ --w: {lado * ficha}px; width: var(--w); height: calc(var(--w) * 1.12); margin-top: calc(var(--w) * -.07);
  display: grid; place-items: center; position: relative;
  background: linear-gradient(158deg, #FFFEF8, #FFF7E6 55%, #F6E9CC);
  border: calc(var(--w) * .012) solid #B7A277; border-radius: 17% / 15%;
  box-shadow: inset 0 calc(var(--w) * .012) 0 #fff, inset 0 calc(var(--w) * -.03) calc(var(--w) * .04) rgba(190,160,105,.25),
    0 calc(var(--w) * .085) 0 #DDCBA5, 0 calc(var(--w) * .105) 0 #A8905F,
    0 calc(var(--w) * .2) calc(var(--w) * .16) rgba(0,0,0,.45); }}
.r {{ font: 760 calc(var(--w) * .82) Fraunces, Georgia, serif; font-variation-settings: 'SOFT' 100; color: #2548B8; line-height: 1;
  margin-top: calc(var(--w) * -.1); position: relative; z-index: 1; }}
.raya {{ position: absolute; left: 19%; right: 19%; bottom: 13%; height: calc(var(--w) * .095); border-radius: 99px; background: #FFDC5E; }}
</style><div class="icono"><div class="ficha"><span class="raya"></span><span class="r">R</span></div></div>"""


def main() -> None:
    with sync_playwright() as p:
        nav = p.chromium.launch()
        for lado in (192, 512):
            for a_sangre in (False, True):
                pag = nav.new_page(viewport={"width": lado, "height": lado})
                pag.goto(BASE)
                pag.set_content(pagina(lado, a_sangre))
                pag.evaluate("document.fonts.ready")
                pag.wait_for_timeout(400)
                nombre = f"icono-{'maskable-' if a_sangre else ''}{lado}.png"
                pag.locator(".icono").screenshot(path=str(SALIDA / nombre), omit_background=True)
                print("  ", nombre)
                pag.close()
        nav.close()


if __name__ == "__main__":
    main()

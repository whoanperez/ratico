"""Dibuja el logo de Ratico para registrar la marca: la ficha de marfil con la R y la palabra «Ratico».

Dos propuestas:
  A) la ficha arriba y la palabra debajo;
  B) la ficha a la izquierda y la palabra al lado.

Antes hay que servir la app (para que tome las letras), en el puerto 8181:
  python -m http.server 8181 --bind 127.0.0.1 --directory "<ruta>/Ratico/app"
Luego, desde la carpeta Ratico:
  python herramientas/hacer_logo.py
Si la app se sirve en otro puerto: variable RATICO_BASE (por ejemplo http://127.0.0.1:8180/).

Deja en tienda/marca/:
  ratico-marca-A.jpg y ratico-marca-B.jpg   450×450, a color, fondo blanco (lo que pide la SIC)
  ratico-marca-A.png y ratico-marca-B.png   2000 px por el lado largo, fondo transparente
  comparar.png                              las dos, en grande y en pequeño, para escoger
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get("RATICO_BASE", "http://127.0.0.1:8181/")
SALIDA = Path(__file__).resolve().parent.parent / "tienda" / "marca"

TINTA = "#1D2440"
ESFERO = "#2548B8"
RESALTADOR = "#FFDC5E"
MANTEL = "#EFE4D0"

LADO_SIC = 450      # la SIC pide 450×450
MARGEN_SIC = 34     # aire alrededor del logo dentro del cuadro
LADO_LARGO = 2000   # el PNG grande

# Todo se mide con --w, el ancho de la ficha. La ficha es la misma del ícono (hacer_iconos.py),
# sin el tapete y con la sombra más suave, porque aquí va sobre fondo claro.
ESTILO = f"""
@font-face {{ font-family: Fraunces; src: url('{BASE}letras/fraunces-soft.woff2'); font-weight: 100 900; }}
@font-face {{ font-family: Atkinson; src: url('{BASE}letras/atkinson-next.woff2'); font-weight: 100 900; }}
html, body {{ margin: 0; background: transparent; }}
.logo {{ display: inline-flex; align-items: center; box-sizing: border-box; vertical-align: top; }}
.logo.a {{ flex-direction: column; padding: calc(var(--w) * .06) calc(var(--w) * .1) calc(var(--w) * .12); }}
.logo.b {{ flex-direction: row; padding: calc(var(--w) * .06) calc(var(--w) * .12) calc(var(--w) * .3) calc(var(--w) * .16); }}
.ficha {{ width: var(--w); height: calc(var(--w) * 1.12); flex: none; box-sizing: border-box;
  display: grid; place-items: center; position: relative;
  background: linear-gradient(158deg, #FFFEF8, #FFF7E6 55%, #F6E9CC);
  border: max(.6px, calc(var(--w) * .012)) solid #B7A277; border-radius: 17% / 15%;
  box-shadow: inset 0 calc(var(--w) * .012) 0 #fff, inset 0 calc(var(--w) * -.03) calc(var(--w) * .04) rgba(190,160,105,.25),
    0 calc(var(--w) * .085) 0 #DDCBA5, 0 calc(var(--w) * .105) 0 #A8905F,
    0 calc(var(--w) * .17) calc(var(--w) * .1) rgba(74,56,24,.20); }}
.r {{ font: 760 calc(var(--w) * .82) Fraunces, Georgia, serif; font-variation-settings: 'SOFT' 100; color: {ESFERO}; line-height: 1;
  margin-top: calc(var(--w) * -.1); position: relative; z-index: 1; }}
.raya {{ position: absolute; left: 19%; right: 19%; bottom: 13%; height: calc(var(--w) * .095); border-radius: 99px; background: {RESALTADOR}; }}
.palabra {{ font-family: Fraunces, Georgia, serif; font-weight: 700; font-variation-settings: 'SOFT' 100;
  color: {TINTA}; line-height: 1; letter-spacing: -.012em; white-space: nowrap; }}
.logo.a .palabra {{ font-size: calc(var(--w) * .57); margin-top: calc(var(--w) * .28); height: .86em; }}
.logo.b .palabra {{ font-size: calc(var(--w) * .92); margin-left: calc(var(--w) * .3); position: relative; top: calc(var(--w) * .035); }}
"""


def logo(tipo: str, w: float) -> str:
    """El logo como HTML. tipo: 'a' (ficha arriba) o 'b' (ficha a la izquierda). w: ancho de la ficha en px."""
    return (f'<div class="logo {tipo}" style="--w:{w}px"><div class="ficha"><span class="raya"></span>'
            f'<span class="r">R</span></div><div class="palabra">Ratico</div></div>')


def pagina(cuerpo: str, mas_estilo: str = "") -> str:
    return f'<!doctype html><meta charset="utf-8"><style>{ESTILO}{mas_estilo}</style>{cuerpo}'


def abrir(nav, ancho: int, alto: int, escala: float, contenido: str):
    ctx = nav.new_context(viewport={"width": ancho, "height": alto}, device_scale_factor=escala)
    pag = ctx.new_page()
    pag.goto(BASE)          # para que las letras se puedan pedir al mismo servidor
    pag.set_content(contenido)
    pag.evaluate("document.fonts.load('700 40px Fraunces').then(() => document.fonts.load('400 20px Atkinson')).then(() => document.fonts.ready)")
    pag.wait_for_timeout(400)
    if not pag.evaluate("document.fonts.check('700 40px Fraunces')"):
        raise SystemExit("No cargó la letra Fraunces: ¿está servida la app en " + BASE + "?")
    return ctx, pag


def medir(nav, tipo: str) -> tuple[float, float]:
    """Ancho y alto del logo cuando la ficha mide 100 px."""
    ctx, pag = abrir(nav, 1200, 800, 1, pagina(logo(tipo, 100)))
    caja = pag.locator(".logo").bounding_box()
    ctx.close()
    return caja["width"], caja["height"]


def hacer_sic(nav, tipo: str, medida: tuple[float, float]) -> None:
    util = LADO_SIC - 2 * MARGEN_SIC
    w = 100 * min(util / medida[0], util / medida[1])
    cuerpo = f'<div class="cuadro">{logo(tipo, round(w, 2))}</div>'
    extra = (f"html, body {{ background: #fff; }} .cuadro {{ width: {LADO_SIC}px; height: {LADO_SIC}px; "
             "display: grid; place-items: center; background: #fff; }")
    ctx, pag = abrir(nav, LADO_SIC, LADO_SIC, 1, pagina(cuerpo, extra))
    nombre = f"ratico-marca-{tipo.upper()}.jpg"
    pag.screenshot(path=str(SALIDA / nombre), type="jpeg", quality=96,
                   clip={"x": 0, "y": 0, "width": LADO_SIC, "height": LADO_SIC})
    ctx.close()
    print("  ", nombre)


def hacer_grande(nav, tipo: str, medida: tuple[float, float]) -> None:
    # Se dibuja con el lado largo en 1000 px justos y se toma al doble: 2000 px.
    w = 100 * 1000 / max(medida)
    ancho = round(medida[0] * w / 100)
    alto = round(medida[1] * w / 100)
    extra = f".logo {{ width: {ancho}px; height: {alto}px; justify-content: center; }}"
    ctx, pag = abrir(nav, ancho + 40, alto + 40, LADO_LARGO / 1000, pagina(logo(tipo, round(w, 3)), extra))
    nombre = f"ratico-marca-{tipo.upper()}.png"
    pag.locator(".logo").screenshot(path=str(SALIDA / nombre), omit_background=True)
    ctx.close()
    print("  ", nombre)


def hacer_comparar(nav, medidas: dict) -> None:
    def a_alto(tipo: str, alto: float) -> str:
        return logo(tipo, round(100 * alto / medidas[tipo][1], 2))

    def a_ancho(tipo: str, ancho: float) -> str:
        return logo(tipo, round(100 * ancho / medidas[tipo][0], 2))

    def columna(tipo: str, titulo: str, nota: str) -> str:
        grande = a_alto(tipo, 380) if tipo == "a" else a_ancho(tipo, 600)
        return f"""<section>
  <h2><b>{tipo.upper()}</b> {titulo}</h2><p class="nota">{nota}</p>
  <div class="grande">{grande}</div>
  <div class="fila">
    <figure><div class="caja blanco">{a_alto(tipo, 64)}</div><figcaption>64 px de alto, sobre blanco</figcaption></figure>
    <figure><div class="caja mantel">{a_alto(tipo, 64)}</div><figcaption>64 px, sobre el mantel</figcaption></figure>
    <figure><div class="caja blanco">{a_alto(tipo, 36)}</div><figcaption>36 px de alto</figcaption></figure>
  </div>
</section>"""

    extra = f"""
html, body {{ background: #fff; }}
.hoja {{ width: 1600px; box-sizing: border-box; padding: 44px 48px 48px; background: #fff; font-family: Atkinson, Arial, sans-serif; color: {TINTA}; }}
h1 {{ font: 700 34px Fraunces, Georgia, serif; font-variation-settings: 'SOFT' 100; margin: 0 0 6px; }}
.sub {{ font-size: 19px; margin: 0 0 30px; color: #4A5170; }}
.dos {{ display: grid; grid-template-columns: 1fr 1fr; gap: 40px; }}
section {{ border: 1.5px solid #E2D8C4; border-radius: 22px; padding: 26px 28px 28px; }}
h2 {{ font: 600 24px Atkinson, Arial, sans-serif; margin: 0; }}
h2 b {{ display: inline-grid; place-items: center; width: 38px; height: 38px; border-radius: 50%; background: {ESFERO}; color: #fff; margin-right: 10px; font-size: 22px; }}
.nota {{ font-size: 17px; color: #4A5170; margin: 8px 0 0; }}
.grande {{ height: 430px; display: grid; place-items: center; }}
.fila {{ display: flex; gap: 16px; align-items: stretch; }}
figure {{ margin: 0; flex: 1 1 0; display: flex; flex-direction: column; }}
.caja {{ flex: 1; min-height: 104px; display: grid; place-items: center; border-radius: 14px; padding: 14px 8px; }}
.caja.blanco {{ background: #fff; border: 1.5px solid #E2D8C4; }}
.caja.mantel {{ background: {MANTEL}; border: 1.5px solid {MANTEL}; }}
figcaption {{ font-size: 15px; color: #4A5170; margin-top: 8px; text-align: center; }}
"""
    cuerpo = f"""<div class="hoja">
<h1>Ratico: dos propuestas de marca</h1>
<p class="sub">La misma ficha y la misma palabra; cambia cómo se acomodan. Arriba, en grande; abajo, como se verían en pequeño.</p>
<div class="dos">
{columna("a", "La ficha arriba, la palabra debajo", "Compacta, casi cuadrada: llena bien el cuadro que pide la SIC.")}
{columna("b", "La ficha a la izquierda, la palabra al lado", "Alargada: en la misma altura, la ficha y la palabra salen más grandes.")}
</div></div>"""
    ctx, pag = abrir(nav, 1600, 900, 1, pagina(cuerpo, extra))
    pag.locator(".hoja").screenshot(path=str(SALIDA / "comparar.png"))
    ctx.close()
    print("   comparar.png")


def main() -> None:
    SALIDA.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        nav = p.chromium.launch()
        medidas = {t: medir(nav, t) for t in ("a", "b")}
        for tipo in ("a", "b"):
            hacer_sic(nav, tipo, medidas[tipo])
            hacer_grande(nav, tipo, medidas[tipo])
        hacer_comparar(nav, medidas)
        nav.close()


if __name__ == "__main__":
    main()

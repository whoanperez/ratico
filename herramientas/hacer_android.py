"""Dibuja el ícono y la pantalla de arranque de Ratico para Android.

Es el hermano de hacer_iconos.py (que hace los íconos de la página): la misma ficha de marfil con la R
azul y la raya amarilla, sobre el tapete verde. Aquí sale con los tamaños y las formas que pide Android.

Antes hay que servir la app (para que tome la letra Fraunces):
  python -m http.server 8180 --bind 127.0.0.1 --directory "<ruta>/Ratico/app"
Luego, desde la carpeta Ratico:
  python herramientas/hacer_android.py
Si la app se sirve en otro puerto: RATICO_BASE=http://127.0.0.1:8182/ python herramientas/hacer_android.py

NO escribe en C:\\Users\\juanc\\Ratico-app. Todo queda en Ratico/android/res/, con las mismas carpetas
del proyecto de Android, para copiarlo después encima de Ratico-app/android/app/src/main/res/:

  mipmap-{mdpi…xxxhdpi}/ic_launcher.png            48 dp   ícono cuadrado (Android 7)
  mipmap-{mdpi…xxxhdpi}/ic_launcher_round.png      48 dp   ícono redondo (Android 7)
  mipmap-{mdpi…xxxhdpi}/ic_launcher_foreground.png 108 dp  la ficha sola, dentro de los 66 dp seguros
  mipmap-{mdpi…xxxhdpi}/ic_launcher_background.png 108 dp  el tapete, a sangre
  mipmap-{mdpi…xxxhdpi}/ic_launcher_monochrome.png 108 dp  la ficha en silueta (íconos temáticos, Android 13)
  mipmap-anydpi-v26/ic_launcher.xml e ic_launcher_round.xml   el ícono adaptable (fondo, primer plano y silueta)
  drawable/splash.webp, drawable-port-*/splash.webp, drawable-land-*/splash.webp   la pantalla de arranque
  drawable-nodpi/splash_icono.png                  el tapete redondo con la ficha (arranque de Android 12 o más)
  values/ic_launcher_background.xml, values/ratico_colores.xml, values/styles.xml

La pantalla de arranque sale en WebP con pérdida (calidad 90): tiene el tejido del mantel y el grano del
paño, y en PNG las doce pesaban 7,6 MB; así pesan unos 0,25 MB y a ojo se ven iguales (Android lee WebP
desde la versión 4; la app pide la 7). Necesita Pillow (pip install pillow). Ojo: en una misma carpeta de
Android no pueden quedar splash.png y splash.webp a la vez (la compilación falla por recurso repetido):
si todavía hay un splash.png viejo, este script avisa cuáles sobran y NO los borra.

Además deja hojas para revisar a ojo en Ratico/android/vista/ (esas no se copian). Si encuentra los
splash.png viejos, arma también arranque-comparar-*.png: el viejo al lado del nuevo, enteros y con lupa.
"""
import base64
import io
import os
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

BASE = os.environ.get("RATICO_BASE", "http://127.0.0.1:8180/")
RAIZ = Path(__file__).resolve().parent.parent
RES = RAIZ / "android" / "res"
VISTA = RAIZ / "android" / "vista"

DENSIDADES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}

CALIDAD_ARRANQUE = 90  # WebP con pérdida para la pantalla de arranque

MANTEL = "#EFE4D0"
TAPETE = "#2E6E52"

RUIDO = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='f'%3E"
         "%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' seed='4'/%3E"
         "%3CfeColorMatrix values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .5 0'/%3E%3C/filter%3E"
         "%3Crect width='140' height='140' filter='url(%23f)' opacity='.22'/%3E%3C/svg%3E")

# Lo común a todas las piezas: la letra, el paño del tapete, el tejido del mantel y la ficha.
# La ficha se mide con --w (su ancho); todo lo demás sale en proporción.
COMUN = f"""
@font-face {{ font-family: Fraunces; src: url('{BASE}letras/fraunces-soft.woff2'); font-weight: 100 900; }}
html, body {{ margin: 0; background: transparent; }}
.lienzo {{ position: relative; display: grid; place-items: center; overflow: hidden; }}
.pano {{ background: url("{RUIDO}") 0 0 / var(--grano, 140px), radial-gradient(circle at 50% 34%, #3F8A69, {TAPETE} 58%, #215340); }}
.mantel {{ background:
  radial-gradient(ellipse at 50% 42%, rgba(255, 250, 238, .55), rgba(255, 250, 238, 0) 62%),
  radial-gradient(ellipse at 50% 50%, rgba(122, 83, 48, 0) 55%, rgba(122, 83, 48, .16)),
  repeating-linear-gradient(0deg, rgba(122, 83, 48, .05) 0 1px, transparent 1px 4px),
  repeating-linear-gradient(90deg, rgba(122, 83, 48, .04) 0 1px, transparent 1px 4px),
  {MANTEL}; }}
.ficha {{ width: var(--w); height: calc(var(--w) * 1.12); margin-top: calc(var(--w) * -.07);
  display: grid; place-items: center; position: relative; box-sizing: border-box;
  background: linear-gradient(158deg, #FFFEF8, #FFF7E6 55%, #F6E9CC);
  border: calc(var(--w) * .012) solid #B7A277; border-radius: 17% / 15%;
  box-shadow: inset 0 calc(var(--w) * .012) 0 #fff, inset 0 calc(var(--w) * -.03) calc(var(--w) * .04) rgba(190,160,105,.25),
    0 calc(var(--w) * .085) 0 #DDCBA5, 0 calc(var(--w) * .105) 0 #A8905F,
    0 calc(var(--w) * .2) calc(var(--w) * .16) rgba(0,0,0,.45); }}
.r {{ font: 760 calc(var(--w) * .82) Fraunces, Georgia, serif; font-variation-settings: 'SOFT' 100; color: #2548B8; line-height: 1;
  margin-top: calc(var(--w) * -.1); position: relative; z-index: 1; }}
.raya {{ position: absolute; left: 19%; right: 19%; bottom: 13%; height: calc(var(--w) * .095); border-radius: 99px; background: #FFDC5E; }}
/* el tapete redondo, como un individual de paño sobre el mantel, con su costura */
.individual {{ width: var(--d); height: var(--d); border-radius: 50%; display: grid; place-items: center; position: relative;
  box-shadow: inset 0 calc(var(--d) * .012) calc(var(--d) * .05) rgba(0,0,0,.42), inset 0 0 0 calc(var(--d) * .006) rgba(0,0,0,.25),
    0 calc(var(--d) * .006) 0 rgba(255,255,255,.55),
    0 calc(var(--d) * .012) calc(var(--d) * .02) rgba(64,44,20,.22), 0 calc(var(--d) * .06) calc(var(--d) * .09) calc(var(--d) * -.03) rgba(64,44,20,.5); }}
.individual::before {{ content: ''; position: absolute; inset: 5.5%; border-radius: 50%;
  border: calc(var(--d) * .009) dashed rgba(255,255,255,.24); }}
"""
FICHA = '<div class="ficha"><span class="raya"></span><span class="r">R</span></div>'


def documento(estilo: str, cuerpo: str) -> str:
    return f'<!doctype html><meta charset="utf-8"><style>{COMUN}{estilo}</style>{cuerpo}'


# ---------- las piezas del ícono (medidas en dp) ----------

def icono_cuadrado() -> str:
    """48 dp: cuadrado de esquinas redondas con el tapete y la ficha (lanzadores viejos)."""
    return documento("""
.lienzo { width: 48px; height: 48px; --grano: 40px; }
.caja { width: 44px; height: 44px; border-radius: 10px; display: grid; place-items: center; overflow: hidden;
  box-shadow: inset 0 0 4px rgba(0,0,0,.35), 0 1px 1.5px rgba(0,0,0,.35); }
.ficha { --w: 25px; }""", f'<div class="lienzo"><div class="caja pano">{FICHA}</div></div>')


def icono_redondo() -> str:
    """48 dp: el mismo, en círculo."""
    return documento("""
.lienzo { width: 48px; height: 48px; --grano: 40px; }
.caja { width: 46px; height: 46px; border-radius: 50%; display: grid; place-items: center; overflow: hidden;
  box-shadow: inset 0 0 4px rgba(0,0,0,.35), 0 1px 1.5px rgba(0,0,0,.35); }
.ficha { --w: 23.500px; }""", f'<div class="lienzo"><div class="caja pano">{FICHA}</div></div>')


def primer_plano() -> str:
    """108 dp, transparente: la ficha sola. Mide 40 dp de ancho: cabe entera en el círculo seguro de 66 dp."""
    return documento("""
.lienzo { width: 108px; height: 108px; }
.ficha { --w: 40px; }""", f'<div class="lienzo">{FICHA}</div>')


def fondo() -> str:
    """108 dp, a sangre: el paño del tapete (cada lanzador lo recorta con su forma)."""
    return documento("""
.lienzo { width: 108px; height: 108px; --grano: 70px; }""", '<div class="lienzo pano"></div>')


def silueta() -> str:
    """108 dp, un solo color: el borde de la ficha, la R y la raya (Android la tiñe con el tema del celular)."""
    return documento("""
.lienzo { width: 108px; height: 108px; }
.ficha { --w: 40px; background: none; border: 3px solid #000; box-shadow: none; margin-top: 0; }
.r { color: #000; } .raya { background: #000; }""", f'<div class="lienzo">{FICHA}</div>')


# ---------- la pantalla de arranque ----------

def arranque_icono() -> str:
    """288 dp, transparente: el individual de paño con la ficha. Todo cabe en el círculo de 192 dp que deja ver Android 12."""
    return documento("""
.lienzo { width: 288px; height: 288px; --grano: 110px; }
.individual { --d: 164px; margin-top: -4px; }
.ficha { --w: 74px; }""", f'<div class="lienzo"><div class="individual pano">{FICHA}</div></div>')


def arranque(ancho: int, alto: int) -> str:
    """El mantel de la mesa, el individual de paño con la ficha y el nombre debajo (Android 7 a 11)."""
    lado = min(ancho, alto)
    return documento(f"""
.lienzo {{ width: {ancho}px; height: {alto}px; --grano: 110px; }}
.grupo {{ display: flex; flex-direction: column; align-items: center; gap: {lado * .055}px; margin-top: {lado * -.03}px; }}
.individual {{ --d: {lado * .5}px; }}
.ficha {{ --w: {lado * .225}px; }}
.nombre {{ font: 720 {lado * .135}px Fraunces, Georgia, serif; font-variation-settings: 'SOFT' 100; letter-spacing: -.025em; line-height: 1;
  color: #1D2440; text-shadow: 0 1px 0 rgba(255,255,255,.6); }}""",
                     f'<div class="lienzo mantel"><div class="grupo"><div class="individual pano">{FICHA}</div><div class="nombre">Ratico</div></div></div>')


# ---------- los XML ----------

ADAPTABLE = """<?xml version="1.0" encoding="utf-8"?>
<!-- Ratico: ícono adaptable. Fondo: el paño del tapete. Primer plano: la ficha de marfil con la R.
     Hecho por Ratico/herramientas/hacer_android.py -->
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@mipmap/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
    <monochrome android:drawable="@mipmap/ic_launcher_monochrome"/>
</adaptive-icon>
"""

COLOR_FONDO = f"""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <!-- el verde del tapete (el ícono adaptable ya usa el paño en PNG; este color queda de respaldo) -->
    <color name="ic_launcher_background">{TAPETE}</color>
</resources>
"""

COLORES = f"""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <!-- Ratico, «la mesa de la casa» -->
    <color name="ratico_mantel">{MANTEL}</color>
    <color name="ratico_tapete">{TAPETE}</color>
</resources>
"""

ESTILOS = """<?xml version="1.0" encoding="utf-8"?>
<resources>

    <!-- Base application theme. -->
    <style name="AppTheme" parent="Theme.AppCompat.Light.DarkActionBar">
        <!-- Customize your theme here. -->
        <item name="colorPrimary">@color/colorPrimary</item>
        <item name="colorPrimaryDark">@color/colorPrimaryDark</item>
        <item name="colorAccent">@color/colorAccent</item>
    </style>

    <!-- La app ya abierta. El fondo de la ventana es el mantel: así no hay un destello blanco
         entre la pantalla de arranque y la primera pantalla de Ratico. -->
    <style name="AppTheme.NoActionBar" parent="Theme.AppCompat.DayNight.NoActionBar">
        <item name="windowActionBar">false</item>
        <item name="windowNoTitle">true</item>
        <item name="android:background">@null</item>
        <item name="android:windowBackground">@color/ratico_mantel</item>
    </style>

    <!-- El arranque.
         Android 12 o más: el sistema pinta el color del mantel y, al centro, el tapete redondo con la ficha.
         Android 7 a 11: se ve drawable/splash.webp (el mantel, el tapete con la ficha y el nombre). -->
    <style name="AppTheme.NoActionBarLaunch" parent="Theme.SplashScreen">
        <item name="windowSplashScreenBackground">@color/ratico_mantel</item>
        <item name="windowSplashScreenAnimatedIcon">@drawable/splash_icono</item>
        <item name="android:background">@drawable/splash</item>
    </style>
</resources>
"""


def escribir(ruta: Path, texto: str) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8", newline="\n")
    print("  ", ruta.relative_to(RAIZ).as_posix())


def comparar(viejo: Path, nuevo: Path, destino: Path) -> None:
    """Una hoja con el arranque viejo (PNG) y el nuevo (WebP): arriba enteros, abajo tres recortes al triple
    (el borde del paño con su costura, la ficha con la R y un pedazo de mantel con el nombre)."""
    a, b = Image.open(viejo).convert("RGB"), Image.open(nuevo).convert("RGB")
    w, h = a.size
    lado = min(w, h)
    c = round(lado * .2)  # lado de cada recorte
    cx, cy = w // 2, round(h / 2 - lado * .1)  # centro del individual de paño, más o menos
    centros = [(cx - round(lado * .2), cy - round(lado * .12)), (cx, cy), (cx, cy + round(lado * .36))]
    lupa = 3
    margen, rotulo = 24, 44
    ancho = max(margen * 3 + w * 2, margen * 3 + c * lupa * 2)
    alto = rotulo + h + margen + (rotulo + c * lupa) * len(centros) + margen
    hoja = Image.new("RGB", (ancho, alto), "#D9D2C3")
    lapiz = ImageDraw.Draw(hoja)
    kb = lambda r: f"{r.stat().st_size / 1024:.0f} KB"
    x1, x2 = margen, ancho // 2 + margen // 2
    lapiz.text((x1, 14), f"VIEJO  {viejo.parent.name}/splash.png  {w} x {h}  {kb(viejo)}", fill="#1D2440", font_size=18)
    lapiz.text((x2, 14), f"NUEVO  {nuevo.parent.name}/splash.webp  calidad {CALIDAD_ARRANQUE}  {kb(nuevo)}", fill="#1D2440", font_size=18)
    hoja.paste(a, (x1, rotulo))
    hoja.paste(b, (x2, rotulo))
    y = rotulo + h + margen
    for (px, py) in centros:
        caja = (max(0, px - c // 2), max(0, py - c // 2), max(0, px - c // 2) + c, max(0, py - c // 2) + c)
        lapiz.text((x1, y + 12), "Con lupa (al triple)", fill="#474D66", font_size=16)
        y += rotulo
        hoja.paste(a.crop(caja).resize((c * lupa, c * lupa), Image.NEAREST), (x1, y))
        hoja.paste(b.crop(caja).resize((c * lupa, c * lupa), Image.NEAREST), (x2, y))
        y += c * lupa
    destino.parent.mkdir(parents=True, exist_ok=True)
    hoja.save(destino)


def main() -> None:
    hechos: list[tuple[Path, int, int]] = []  # para comprobar los tamaños al final

    with sync_playwright() as p:
        nav = p.chromium.launch()

        def dibujar(html: str, ancho: int, alto: int, escala: float, destino: Path, webp: bool = False) -> None:
            contexto = nav.new_context(viewport={"width": ancho, "height": alto}, device_scale_factor=escala)
            pag = contexto.new_page()
            pag.goto(BASE)  # para que la letra se pueda pedir desde el mismo origen
            pag.set_content(html)
            pag.evaluate("document.fonts.load('760 40px Fraunces').then(() => document.fonts.ready)")
            pag.wait_for_timeout(350)
            destino.parent.mkdir(parents=True, exist_ok=True)
            recorte = {"x": 0, "y": 0, "width": ancho, "height": alto}
            if webp:
                # se dibuja igual que antes y se guarda en WebP con pérdida (sin transparencia: el arranque es opaco)
                png = pag.screenshot(clip=recorte)
                Image.open(io.BytesIO(png)).convert("RGB").save(destino, "WEBP", quality=CALIDAD_ARRANQUE, method=6)
            else:
                pag.screenshot(path=str(destino), omit_background=True, clip=recorte)
            hechos.append((destino, round(ancho * escala), round(alto * escala)))
            print("  ", destino.relative_to(RAIZ).as_posix())
            contexto.close()

        print("Ícono")
        for nombre, escala in DENSIDADES.items():
            carpeta = RES / f"mipmap-{nombre}"
            dibujar(icono_cuadrado(), 48, 48, escala, carpeta / "ic_launcher.png")
            dibujar(icono_redondo(), 48, 48, escala, carpeta / "ic_launcher_round.png")
            dibujar(primer_plano(), 108, 108, escala, carpeta / "ic_launcher_foreground.png")
            dibujar(fondo(), 108, 108, escala, carpeta / "ic_launcher_background.png")
            dibujar(silueta(), 108, 108, escala, carpeta / "ic_launcher_monochrome.png")

        print("Pantalla de arranque")
        dibujar(arranque(480, 320), 480, 320, 1, RES / "drawable" / "splash.webp", webp=True)
        for nombre, escala in DENSIDADES.items():
            dibujar(arranque(320, 480), 320, 480, escala, RES / f"drawable-port-{nombre}" / "splash.webp", webp=True)
            dibujar(arranque(480, 320), 480, 320, escala, RES / f"drawable-land-{nombre}" / "splash.webp", webp=True)
        dibujar(arranque_icono(), 288, 288, 3, RES / "drawable-nodpi" / "splash_icono.png")

        print("XML")
        escribir(RES / "mipmap-anydpi-v26" / "ic_launcher.xml", ADAPTABLE)
        escribir(RES / "mipmap-anydpi-v26" / "ic_launcher_round.xml", ADAPTABLE)
        escribir(RES / "values" / "ic_launcher_background.xml", COLOR_FONDO)
        escribir(RES / "values" / "ratico_colores.xml", COLORES)
        escribir(RES / "values" / "styles.xml", ESTILOS)

        # ---------- hojas para revisar a ojo (no se copian a Android) ----------
        print("Vistas para revisar")

        def dato(ruta: Path) -> str:
            return "data:image/png;base64," + base64.b64encode(ruta.read_bytes()).decode("ascii")

        x4 = RES / "mipmap-xxxhdpi"
        capa = lambda forma: (f'<div class="adaptable {forma}"><img src="{dato(x4 / "ic_launcher_background.png")}">'
                              f'<img src="{dato(x4 / "ic_launcher_foreground.png")}"></div>')
        hoja_iconos = documento("""
body { background: #D9D2C3; font: 600 15px system-ui, sans-serif; color: #1D2440; }
.hoja { display: grid; grid-template-columns: repeat(4, 220px); gap: 26px 18px; padding: 28px; width: max-content; }
.una { display: grid; justify-items: center; gap: 10px; text-align: center; }
.una > img { width: 192px; height: 192px; }
.chico { display: flex; gap: 14px; align-items: center; height: 192px; }
/* el ícono adaptable: lienzo de 108 dp del que el lanzador deja ver los 72 dp del centro */
.adaptable { width: 192px; height: 192px; position: relative; overflow: hidden; box-shadow: 0 6px 14px -4px rgba(0,0,0,.45); }
.adaptable img { position: absolute; width: 288px; height: 288px; left: -48px; top: -48px; }
.circulo { border-radius: 50%; } .ardilla { border-radius: 30%; } .recto { border-radius: 14%; }
.gota { border-radius: 50% 50% 50% 50% / 50% 50% 50% 50%; clip-path: path('M96 0C150 0 192 42 192 96V192H96C42 192 0 150 0 96S42 0 96 0Z'); }
.tema { background: #C9DDF3; position: relative; border-radius: 50%; width: 192px; height: 192px; overflow: hidden; }
.tema span { position: absolute; left: -48px; top: -48px; width: 288px; height: 288px; background: #1B3A5C; -webkit-mask: var(--m) center / contain no-repeat; mask: var(--m) center / contain no-repeat; }
""", f"""<div class="hoja">
<div class="una"><img src="{dato(x4 / 'ic_launcher.png')}">Cuadrado (Android 7)</div>
<div class="una"><img src="{dato(x4 / 'ic_launcher_round.png')}">Redondo (Android 7)</div>
<div class="una"><div class="chico"><img src="{dato(RES / 'mipmap-mdpi' / 'ic_launcher.png')}"><img src="{dato(RES / 'mipmap-hdpi' / 'ic_launcher.png')}"><img src="{dato(RES / 'mipmap-xhdpi' / 'ic_launcher_round.png')}"></div>Tamaño real: 48, 72 y 96 px</div>
<div class="una"><div class="tema"><span style="--m: url('{dato(x4 / 'ic_launcher_monochrome.png')}')"></span></div>Temático (Android 13)</div>
<div class="una">{capa('circulo')}Adaptable: círculo</div>
<div class="una">{capa('ardilla')}Adaptable: Samsung</div>
<div class="una">{capa('recto')}Adaptable: cuadrado</div>
<div class="una">{capa('gota')}Adaptable: gota</div>
</div>""")
        contexto = nav.new_context(viewport={"width": 1000, "height": 620}, device_scale_factor=2)
        pag = contexto.new_page()
        pag.set_content(hoja_iconos)
        pag.wait_for_timeout(300)
        VISTA.mkdir(parents=True, exist_ok=True)
        pag.locator(".hoja").screenshot(path=str(VISTA / "iconos-android.png"))
        print("  ", (VISTA / "iconos-android.png").relative_to(RAIZ).as_posix())

        # el arranque de Android 12 o más en la tablet acostada (1280 x 800): color del mantel y el ícono de 288 dp
        # del que se ve el círculo de 192 dp (la tablet del papá es mdpi alto: aquí se pinta a 1 px por dp)
        hoja_arranque = documento(f"""
.sistema {{ width: 1280px; height: 800px; background: {MANTEL}; display: grid; place-items: center; }}
.sistema img {{ width: 288px; height: 288px; clip-path: circle(96px); }}""",
                                  f'<div class="sistema"><img src="{dato(RES / "drawable-nodpi" / "splash_icono.png")}"></div>')
        pag.set_viewport_size({"width": 1280, "height": 800})
        pag.set_content(hoja_arranque)
        pag.wait_for_timeout(300)
        pag.screenshot(path=str(VISTA / "arranque-android-12-tablet.png"))
        print("  ", (VISTA / "arranque-android-12-tablet.png").relative_to(RAIZ).as_posix())
        contexto.close()
        nav.close()

    # ---------- el arranque viejo (PNG) contra el nuevo (WebP), para revisar a ojo ----------
    viejos = sorted(RES.glob("drawable*/splash.png"))
    for carpeta in ("drawable-port-xxhdpi", "drawable-land-xxhdpi", "drawable-port-mdpi"):
        viejo, nuevo = RES / carpeta / "splash.png", RES / carpeta / "splash.webp"
        if viejo.exists() and nuevo.exists():
            destino = VISTA / f"arranque-comparar-{carpeta.removeprefix('drawable-')}.png"
            comparar(viejo, nuevo, destino)
            print("  ", destino.relative_to(RAIZ).as_posix())

    # ---------- comprobar que cada imagen salió del tamaño que pide Android ----------
    malos = []
    for ruta, ancho, alto in hechos:
        with Image.open(ruta) as im:
            w, h = im.size
        if (w, h) != (ancho, alto):
            malos.append(f"{ruta.relative_to(RAIZ).as_posix()}: {w} x {h} (debía ser {ancho} x {alto})")
    print()
    if malos:
        print("Tamaños que no cuadran:")
        for m in malos:
            print(" -", m)
        raise SystemExit(1)
    print(f"{len(hechos)} imágenes con el tamaño exacto, y 5 XML, en {RES.relative_to(RAIZ).as_posix()}/")
    peso = sum(f.stat().st_size for f in RES.rglob("*") if f.is_file() and f not in viejos)
    print(f"La carpeta pesa {peso / 1e6:.2f} MB sin contar los splash.png viejos.")
    if viejos:
        print()
        print(f"OJO: quedan {len(viejos)} splash.png viejos ({sum(f.stat().st_size for f in viejos) / 1e6:.1f} MB). Hay que borrarlos, aquí y en")
        print("Ratico-app/android/app/src/main/res/, antes de compilar: con splash.png y splash.webp juntos la compilación falla.")
        for f in viejos:
            print("  -", f.relative_to(RAIZ).as_posix())


if __name__ == "__main__":
    main()

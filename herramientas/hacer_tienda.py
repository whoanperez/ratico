"""Rehace las piezas gráficas de la ficha de Google Play, en tienda/graficos/.

Desde la carpeta Ratico:
  python herramientas/hacer_tienda.py                  todo
  python herramientas/hacer_tienda.py capturas         solo las capturas (teléfono y tablet)
  python herramientas/hacer_tienda.py destacada icono  solo esas piezas
  python herramientas/hacer_tienda.py vista            solo las hojas para revisar

El script sirve la app él mismo en un puerto libre (8182 o el siguiente) y lo cierra al final por su
número de proceso. Si la app ya está servida en otra parte: variable RATICO_BASE
(por ejemplo RATICO_BASE=http://127.0.0.1:8180/), y entonces no abre ni cierra nada.

Qué deja:
  destacada-A.png, destacada-B.png   1024×500, PNG de 24 bits sin transparencia (dos propuestas)
  icono-512.png                      512×512, PNG de 32 bits, cuadrado y a sangre (Google le pone la máscara y la sombra)
  telefono/01-… a 08-….png           1080×1920 (9:16), PNG de 24 bits
  tablet/01-… a 06-….png             2560×1440 (16:9, acostadas), PNG de 24 bits; sirven para 7 y 10 pulgadas
  alternativas/                      la portada sin las dos líneas que dicen «sin anuncios» y «sin publicidad»
  vista.png, vista-telefono.png, vista-tablet.png   hojas para revisar a ojo

Las capturas salen de la app de verdad. El avance que se ve es de demostración: se pone en el
almacenamiento del navegador de las capturas (la misma clave que usa la app) y lo demás se juega
tocando la pantalla, como una persona. No se toca nada de app/.

Reglas de Google que este script respeta: sin precio, sin «gratis», sin «nuevo», sin calificaciones
ni premios; las imágenes dicen solo «Ratico».
"""
import datetime
import json
import os
import random
import socket
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
APP = RAIZ / "app"
DATOS = APP / "datos"
SALIDA = RAIZ / "tienda" / "graficos"
BASE = os.environ.get("RATICO_BASE", "")

CLAVE = "matatiempo.v1"   # la clave de guardado de la app (no se cambia: ver CLAUDE.md)

TINTA = "#1D2440"
ESFERO = "#2548B8"
RESALTADOR = "#FFDC5E"
MANTEL = "#EFE4D0"
HOJA = "#FFFDF8"

# 405 × 720 a 8/3 da 1080 × 1920 justos. Es el ancho de un celular corriente (un Pixel mide 412);
# con 360 × 640 el sudoku no cabe entero en una pantalla tan bajita.
TELEFONO = {"ancho": 405, "alto": 720, "escala": 8 / 3}
# La sopa de letras no cabe entera en 405 × 720 (los botones de abajo salían cortados). En 468 × 832,
# que también da 1080 × 1920 justos, cabe sin rodar: esa captura se toma en un celular un poco más ancho.
TELEFONO_SOPA = {"ancho": 468, "alto": 832, "escala": 1080 / 468}
TABLET = {"ancho": 1280, "alto": 720, "escala": 2}       # 2560 × 1440

sudoku = json.loads((DATOS / "sudoku.json").read_text(encoding="utf-8"))
sopa = json.loads((DATOS / "sopa.json").read_text(encoding="utf-8"))
solitario = json.loads((DATOS / "solitario.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- servir la app

def puerto_libre(desde: int = 8182) -> int:
    for puerto in range(desde, desde + 40):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", puerto))
                return puerto
            except OSError:
                continue
    raise SystemExit("No hay un puerto libre entre 8182 y 8221.")


def servir():
    """Sirve app/ y devuelve (proceso, dirección). Con RATICO_BASE no abre nada."""
    if BASE:
        return None, BASE if BASE.endswith("/") else BASE + "/"
    puerto = puerto_libre()
    proceso = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(puerto), "--bind", "127.0.0.1", "--directory", str(APP)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", puerto), timeout=0.2).close()
            break
        except OSError:
            time.sleep(0.1)
    print(f"App servida en el puerto {puerto} (proceso {proceso.pid}).")
    return proceso, f"http://127.0.0.1:{puerto}/"


def cerrar(proceso) -> None:
    if not proceso:
        return
    if os.name == "nt":   # en Windows, por su número de proceso
        subprocess.run(["taskkill", "/PID", str(proceso.pid), "/F"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        proceso.terminate()
    proceso.wait(timeout=10)
    print(f"Servidor cerrado (proceso {proceso.pid}).")


# ---------------------------------------------------------------- guardar las imágenes

def guardar(pagina, ruta: Path, recorte=None, con_alfa: bool = False) -> None:
    """Toma la captura y la deja como PNG de 24 bits (sin transparencia) o de 32 bits."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    pagina.screenshot(path=str(ruta), clip=recorte, animations="disabled" if recorte else "allow")
    img = Image.open(ruta)
    img = img.convert("RGBA" if con_alfa else "RGB")
    if not recorte:
        debe = (1080, 1920) if img.height > img.width else (2560, 1440)
        if img.size != debe:
            raise SystemExit(f"{ruta.name} salió de {img.width}×{img.height} y debía ser de {debe[0]}×{debe[1]}.")
    img.save(ruta, optimize=True)
    print(f"   {ruta.relative_to(SALIDA)}  {img.width}×{img.height}")


# ---------------------------------------------------------------- el avance de demostración

def avance_demo(dias: int = 6) -> dict:
    """El avance de una persona que lleva unos días seguidos jugando (seis: al terminar un nivel hoy gana
    el sello «Una semana»). Solo para las capturas."""
    hoy = datetime.date.today()
    dia = lambda atras: (hoy - datetime.timedelta(days=atras)).isoformat()
    azar = random.Random(2026)

    def hechos(cuantos: int, base: int, hace: int) -> dict:
        # los más viejos, hace más días; los últimos, ayer
        return {str(n): {"segundos": base + azar.randint(-40, 40), "pistas": 0 if n % 3 else 1,
                         "fecha": dia(1 + (cuantos - n) * hace // max(cuantos, 1))}
                for n in range(1, cuantos + 1)}

    return {
        "version": 1,
        "hechos": {
            "sudoku/facil": hechos(26, 500, 24),
            "sudoku/medio": hechos(5, 800, 12),
            "solitario/todos": hechos(11, 240, 20),
            "sopa/facil": hechos(8, 200, 22),
            "sopa/medio": hechos(5, 300, 9),
            "sopa/dificil": hechos(2, 420, 4),
        },
        "tiempos": {
            "sudoku/facil": [512, 478, 530, 495, 468, 521, 489],
            "sudoku/medio": [820, 790, 845, 801, 812],
            "solitario/todos": [250, 231, 262, 244, 238, 255, 247],
            "sopa/facil": [205, 188, 214, 196, 201, 192, 208],
            "sopa/medio": [312, 287, 330, 298, 305],
            "sopa/dificil": [431, 409],
        },
        "dias": [dia(n) for n in range(dias, 0, -1)],
        "sellos": {"primero": dia(24), "cinco": dia(21), "sin-pistas": dia(24), "los-tres": dia(22),
                   "diez": dia(16), "racha-3": dia(4), "veinticinco": dia(8)},
        # Partidas que quedaron a medias «ayer», con el tiempo que ya llevaban: al terminarlas en la
        # captura, la app dice un tiempo de persona y no los segundos que tarda el script.
        "enCurso": {
            "sopa": {"dificultad": "medio", "nivel": 6, "halladas": [], "pistas": 0, "segundos": 228,
                     "cuando": int(time.time() * 1000) - 86_400_000},
            "sudoku": {"dificultad": "facil", "nivel": 27, "tablero": sudoku["facil"][26]["tablero"],
                       "notas": [0] * 81, "historial": [], "pistas": 0, "segundos": 395,
                       "cuando": int(time.time() * 1000) - 90_000_000},
        },
        "ajustes": {"letra": "grande", "sonido": True},
    }


def abrir(nav, base: str, medida: dict, dias: int = 6):
    """Un navegador limpio con el avance de demostración puesto antes de que arranque la app."""
    ctx = nav.new_context(viewport={"width": medida["ancho"], "height": medida["alto"]},
                          device_scale_factor=medida["escala"], has_touch=True, is_mobile=False,
                          service_workers="block", locale="es-CO")
    pagina = ctx.new_page()
    pagina.goto(base + "letras/LICENCIA-Fraunces.txt")   # una página cualquiera del mismo sitio, sin la app
    pagina.evaluate("([k, v]) => localStorage.setItem(k, v)", [CLAVE, json.dumps(avance_demo(dias))])
    pagina.goto(base)
    pagina.wait_for_selector(".tarjeta")
    pagina.evaluate("document.fonts.ready")
    pagina.wait_for_timeout(500)
    return ctx, pagina


def ir(pagina, base: str, ruta: str, espera: str) -> None:
    """Va a una pantalla como lo hace la app: cambiando la dirección (#/sudoku/medio/6)."""
    pagina.evaluate("(r) => { location.hash = '#/' + r; }", ruta)
    pagina.wait_for_selector(espera)
    pagina.wait_for_timeout(450)


def al_inicio(pagina) -> None:
    pagina.evaluate("() => { location.hash = '#/'; }")
    pagina.wait_for_selector(".tarjeta")
    pagina.wait_for_timeout(450)


def tocar(pagina, selector: str) -> None:
    pagina.locator(selector).first.click()


# ---------------------------------------------------------------- jugar para las capturas

def candidatos(tablero: list[int], i: int) -> list[int]:
    f, c = divmod(i, 9)
    vistos = set()
    for k in range(9):
        vistos.add(tablero[f * 9 + k])
        vistos.add(tablero[k * 9 + c])
    for df in range(3):
        for dc in range(3):
            vistos.add(tablero[(f // 3 * 3 + df) * 9 + c // 3 * 3 + dc])
    return [v for v in range(1, 10) if v not in vistos]


def sudoku_a_medias(pagina, base: str, dificultad: str, nivel: int, puestos: int, semilla: int) -> None:
    """Pone números buenos, anota tres casillas a lápiz y pide una pista que explique el porqué."""
    dato = sudoku[dificultad][nivel - 1]
    ir(pagina, base, f"sudoku/{dificultad}/{nivel}", ".su-tablero")
    tablero = [int(v) for v in dato["tablero"]]
    solucion = [int(v) for v in dato["solucion"]]
    azar = random.Random(semilla)
    vacias = [i for i in range(81) if not tablero[i]]
    azar.shuffle(vacias)
    for i in vacias[:puestos]:
        tocar(pagina, f"[data-casilla='{i}']")
        tocar(pagina, f"[data-num='{solucion[i]}']")
        tablero[i] = solucion[i]
    # tres casillas con anotaciones a lápiz (las que tienen dos o tres números posibles)
    dudosas = [i for i in vacias[puestos:] if 2 <= len(candidatos(tablero, i)) <= 3][:3]
    tocar(pagina, "[data-accion=lapiz]")
    for i in dudosas:
        tocar(pagina, f"[data-casilla='{i}']")
        for v in candidatos(tablero, i):
            tocar(pagina, f"[data-num='{v}']")
    tocar(pagina, "[data-accion=lapiz]")
    tocar(pagina, "[data-accion=pista]")
    pagina.wait_for_timeout(2300)   # que termine de latir la casilla de la pista
    return pagina.locator(".aviso").inner_text().strip()


def sudoku_terminar(pagina, dificultad: str, nivel: int) -> None:
    """Llena lo que falta, tocando casilla y número."""
    solucion = sudoku[dificultad][nivel - 1]["solucion"]
    for i in range(81):
        if pagina.locator(".fin").count():
            break
        casilla = pagina.locator(f"[data-casilla='{i}']")
        if casilla.locator(".su-num").count():
            continue
        casilla.click()
        tocar(pagina, f"[data-num='{solucion[i]}']")
    pagina.wait_for_selector(".fin")
    pagina.wait_for_timeout(2600)   # el sello cae y se estampa


def solitario_a_medias(pagina, base: str, nivel: int, parejas: int, en_bandeja: int) -> None:
    """Junta unas parejas (en el orden en que el tablero tiene salida) y deja fichas esperando la suya en la bandeja."""
    dato = solitario[nivel - 1]
    orden = dato["solucion"]
    ir(pagina, base, f"solitario/{nivel}", ".mesa .ficha")
    for ficha in orden[:parejas * 2]:
        tocar(pagina, f".mesa .ficha[data-id='{ficha}']")
        pagina.wait_for_timeout(120)
    pagina.wait_for_timeout(700)   # la última pareja se va de la bandeja
    # de las parejas que siguen, la primera ficha de cada una, si está libre
    puestas = 0
    for k in range(parejas * 2, len(orden), 2):
        if puestas >= en_bandeja:
            break
        for una in orden[k:k + 2]:
            ficha = pagina.locator(f".mesa .ficha[data-id='{una}']:not(.tapada)")
            if ficha.count():
                ficha.click()
                puestas += 1
                pagina.wait_for_timeout(250)
                break
    pagina.wait_for_timeout(600)


def sopa_hallar(pagina, dato: dict, cuantas: int) -> None:
    hechas = 0
    for palabra in dato["palabras"]:
        if hechas >= cuantas:
            break
        if pagina.locator(f".so-palabra.hallada[data-palabra='{palabra['palabra']}']").count():
            continue
        (f1, c1), (f2, c2) = palabra["celdas"][0], palabra["celdas"][-1]
        tocar(pagina, f"[data-celda='{f1},{c1}']")
        tocar(pagina, f"[data-celda='{f2},{c2}']")
        hechas += 1
        pagina.wait_for_timeout(200)


# ---------------------------------------------------------------- capturas

OCULTAR_LEMAS = ".portada-lema, .promesa { visibility: hidden !important; }"


def capturas_telefono(nav, base: str) -> None:
    print("Capturas de teléfono (1080×1920):")
    carpeta = SALIDA / "telefono"
    ctx, pagina = abrir(nav, base, TELEFONO)

    # 2. Sudoku a medias, con notas de lápiz y la pista que explica
    aviso = sudoku_a_medias(pagina, base, "medio", 6, puestos=17, semilla=11)
    print("     pista del sudoku:", aviso)
    guardar(pagina, carpeta / "02-sudoku-pista.png")

    # 1. La portada, con «Seguir donde iba» (el sudoku que quedó a medias)
    al_inicio(pagina)
    guardar(pagina, carpeta / "01-portada.png")
    estilo = pagina.add_style_tag(content=OCULTAR_LEMAS)
    guardar(pagina, SALIDA / "alternativas" / "telefono-01-portada-sin-lema.png")
    estilo.evaluate("e => e.remove()")

    # 3. Tablero de fichas a medias, con fichas en la bandeja
    solitario_a_medias(pagina, base, 12, parejas=4, en_bandeja=3)
    guardar(pagina, carpeta / "03-fichas.png")

    # 5. El sello que se estampa al terminar (la sopa de «Pájaros de Colombia», jugada completa)
    dato = sopa["medio"][5]
    al_inicio(pagina)
    ir(pagina, base, "sopa/medio/6", ".so-cuadricula")
    sopa_hallar(pagina, dato, 99)
    pagina.wait_for_selector(".fin")
    pagina.wait_for_timeout(2600)
    guardar(pagina, carpeta / "05-sello.png")

    # 6. Ajustes, con la letra «Muy grande»
    al_inicio(pagina)
    ir(pagina, base, "ajustes", "[data-letra=muy-grande]")
    tocar(pagina, "[data-letra=muy-grande]")
    pagina.wait_for_timeout(500)
    guardar(pagina, carpeta / "06-letra-muy-grande.png")
    tocar(pagina, "[data-letra=grande]")

    # 7. La lista de niveles por hojas
    al_inicio(pagina)
    ir(pagina, base, "sudoku/facil", ".niveles .nivel")
    guardar(pagina, carpeta / "07-niveles.png")

    # 8. El álbum de sellos
    al_inicio(pagina)
    ir(pagina, base, "sellos", ".album")
    guardar(pagina, carpeta / "08-sellos.png")
    ctx.close()

    # 4. Sopa de letras con palabras encontradas, en la pantalla donde cabe entera (ver TELEFONO_SOPA)
    ctx, pagina = abrir(nav, base, TELEFONO_SOPA)
    ir(pagina, base, "sopa/medio/6", ".so-cuadricula")
    sopa_hallar(pagina, dato, 5)
    pagina.wait_for_timeout(400)
    sobra = pagina.evaluate("document.documentElement.scrollHeight - innerHeight")
    if sobra > 0:
        print(f"     OJO: la sopa no cabe entera, sobran {sobra} px")
    guardar(pagina, carpeta / "04-sopa.png")
    ctx.close()


def capturas_tablet(nav, base: str) -> None:
    print("Capturas de tablet, acostadas (2560×1440):")
    carpeta = SALIDA / "tablet"
    # Cinco días de racha: al terminar el sudoku no hay sello nuevo, y así la pantalla final cabe entera,
    # con sus dos botones (con el recuadro «Ganaste un sello» el botón «Siguiente» salía cortado abajo).
    ctx, pagina = abrir(nav, base, TABLET, dias=5)

    # 1. Sudoku a medias con pista
    aviso = sudoku_a_medias(pagina, base, "facil", 27, puestos=14, semilla=5)
    print("     pista del sudoku:", aviso)
    guardar(pagina, carpeta / "01-sudoku-pista.png")

    # 4. (se toma ahora, se numera después) El sello al terminar ese sudoku
    sudoku_terminar(pagina, "facil", 27)
    sobra = pagina.evaluate("document.documentElement.scrollHeight - innerHeight")
    if sobra > 0:
        print(f"     OJO: la pantalla del sello no cabe entera, sobran {sobra} px")
    guardar(pagina, carpeta / "04-sello.png")

    # 2. Tablero de fichas grande, a medias
    al_inicio(pagina)
    solitario_a_medias(pagina, base, 20, parejas=9, en_bandeja=3)
    guardar(pagina, carpeta / "02-fichas.png")

    # 3. Sopa difícil con palabras encontradas
    al_inicio(pagina)
    ir(pagina, base, "sopa/dificil/3", ".so-cuadricula")
    sopa_hallar(pagina, sopa["dificil"][2], 6)
    pagina.wait_for_timeout(400)
    guardar(pagina, carpeta / "03-sopa.png")

    # 5. La lista de niveles por hojas
    al_inicio(pagina)
    ir(pagina, base, "sudoku/facil", ".niveles .nivel")
    guardar(pagina, carpeta / "05-niveles.png")

    # 6. El álbum de sellos
    al_inicio(pagina)
    ir(pagina, base, "sellos", ".album")
    guardar(pagina, carpeta / "06-sellos.png")
    ctx.close()



# ---------------------------------------------------------------- destacada, ícono y hojas de revisión

RUIDO = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='f'%3E"
         "%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' seed='4'/%3E"
         "%3CfeColorMatrix values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .5 0'/%3E%3C/filter%3E"
         "%3Crect width='140' height='140' filter='url(%23f)' opacity='.22'/%3E%3C/svg%3E")


def estilo_comun(base: str) -> str:
    """Letras, la ficha de la R (la misma del ícono y del logo B) y las fichas de marfil con su dibujo."""
    return f"""
@font-face {{ font-family: Fraunces; src: url('{base}letras/fraunces-soft.woff2'); font-weight: 100 900; }}
@font-face {{ font-family: Atkinson; src: url('{base}letras/atkinson-next.woff2'); font-weight: 100 900; unicode-range: U+0-2F, U+31-10FFFF; }}
html, body {{ margin: 0; background: #fff; }}
* {{ box-sizing: border-box; }}
.mantel {{ background:
    repeating-linear-gradient(0deg, rgba(122,83,48,.05) 0 1px, transparent 1px 4px),
    repeating-linear-gradient(90deg, rgba(122,83,48,.04) 0 1px, transparent 1px 4px), {MANTEL}; }}
.tapete {{ background: url("{RUIDO}"), radial-gradient(ellipse at 50% 34%, #3F8A69, #2E6E52 58%, #215340); }}
.ficha-r {{ width: var(--w); height: calc(var(--w) * 1.12); flex: none; display: grid; place-items: center; position: relative;
  background: linear-gradient(158deg, #FFFEF8, #FFF7E6 55%, #F6E9CC);
  border: max(.6px, calc(var(--w) * .012)) solid #B7A277; border-radius: 17% / 15%;
  box-shadow: inset 0 calc(var(--w) * .012) 0 #fff, inset 0 calc(var(--w) * -.03) calc(var(--w) * .04) rgba(190,160,105,.25),
    0 calc(var(--w) * .085) 0 #DDCBA5, 0 calc(var(--w) * .105) 0 #A8905F,
    0 calc(var(--w) * .2) calc(var(--w) * .16) var(--sombra, rgba(74,56,24,.26)); }}
.ficha-r .r {{ font: 760 calc(var(--w) * .82) Fraunces, Georgia, serif; font-variation-settings: 'SOFT' 100; color: {ESFERO}; line-height: 1;
  margin-top: calc(var(--w) * -.1); position: relative; z-index: 1; }}
.ficha-r .raya {{ position: absolute; left: 19%; right: 19%; bottom: 13%; height: calc(var(--w) * .095); border-radius: 99px; background: {RESALTADOR}; }}
.logo {{ display: flex; align-items: center; }}
.logo .palabra {{ font: 700 calc(var(--w) * .92) Fraunces, Georgia, serif; font-variation-settings: 'SOFT' 100; color: {TINTA};
  line-height: 1; letter-spacing: -.012em; white-space: nowrap; margin-left: calc(var(--w) * .3); position: relative; top: calc(var(--w) * .035); }}
.fm {{ position: absolute; width: var(--w); height: calc(var(--w) * 1.12); display: grid; place-items: center;
  background: linear-gradient(158deg, #FFFEF8, #FFF7E6 55%, #F6E9CC); border: 1.5px solid #B7A277; border-radius: 17% / 15%;
  box-shadow: inset 0 1.5px 0 #fff, inset 0 -3px 4px rgba(190,160,105,.22),
    0 calc(var(--w) * .08) 0 #DDCBA5, 0 calc(var(--w) * .1) 0 #A8905F, 2px calc(var(--w) * .19) calc(var(--w) * .13) rgba(0,0,0,.42); }}
.fm svg {{ width: 78%; height: auto; display: block; }}
"""


LOGO = '<div class="logo"><div class="ficha-r"><span class="raya"></span><span class="r">R</span></div><div class="palabra">Ratico</div></div>'


def dibujos(pagina, base: str) -> dict:
    """Los dibujos de las fichas, tomados de la app (js/fichas.js)."""
    return pagina.evaluate("""async (base) => {
        const m = await import(base + 'js/fichas.js');
        return Object.fromEntries(m.TIPOS_DIBUJADOS.map((t) => [t, m.dibujoFicha(t)]));
    }""", base)


def ficha(d: dict, tipo: str, x: float, y: float, w: float, giro: float = 0) -> str:
    return f'<div class="fm" style="left:{x}px;top:{y}px;--w:{w}px;transform:rotate({giro}deg)">{d[tipo]}</div>'


def pagina_suelta(nav, base: str, ancho: int, alto: int, escala: float = 1):
    ctx = nav.new_context(viewport={"width": ancho, "height": alto}, device_scale_factor=escala, service_workers="block")
    pagina = ctx.new_page()
    pagina.goto(base + "letras/LICENCIA-Fraunces.txt")
    return ctx, pagina


def pintar(pagina, contenido: str) -> None:
    pagina.set_content(contenido)
    pagina.evaluate("document.fonts.load('700 40px Fraunces').then(() => document.fonts.load('600 20px Atkinson')).then(() => document.fonts.ready)")
    pagina.wait_for_timeout(500)
    if not pagina.evaluate("document.fonts.check('700 40px Fraunces')"):
        raise SystemExit("No cargó la letra Fraunces.")


# Lo que va sobre la mesa, visto desde arriba.
POCILLO_ARRIBA = """<svg viewBox="0 0 150 120" width="150" height="120">
  <ellipse cx="66" cy="70" rx="52" ry="50" fill="#402C14" opacity=".22"/>
  <path d="M100 58h36" fill="none" stroke="#1D2440" stroke-width="21" stroke-linecap="round"/>
  <path d="M100 58h36" fill="none" stroke="#FFFDF8" stroke-width="15" stroke-linecap="round"/>
  <circle cx="60" cy="58" r="50" fill="#FFFDF8" stroke="#1D2440" stroke-width="3"/>
  <circle cx="60" cy="58" r="44.500" fill="none" stroke="#2548B8" stroke-width="7"/>
  <circle cx="60" cy="58" r="40" fill="#5B391E" stroke="#1D2440" stroke-width="2"/>
  <path d="M34 50c8-14 26-20 42-12" fill="none" stroke="#8A5C36" stroke-width="4" stroke-linecap="round"/>
</svg>"""

ESFERO_ARRIBA = """<svg viewBox="0 0 330 30" width="330" height="30">
  <rect x="6" y="9" width="300" height="18" rx="9" fill="#402C14" opacity=".2"/>
  <path d="M296 6h14l16 7.500v3L310 24h-14z" fill="#D9DCE8" stroke="#1D2440" stroke-width="2" stroke-linejoin="round"/>
  <path d="M320 12.500l7 2.500-7 2.500z" fill="#1D2440"/>
  <rect x="4" y="4" width="294" height="22" rx="7" fill="#2548B8" stroke="#1D2440" stroke-width="2"/>
  <rect x="72" y="8" width="218" height="4.500" rx="2.250" fill="#fff" opacity=".35"/>
  <rect x="4" y="4" width="62" height="22" rx="7" fill="#18317F" stroke="#1D2440" stroke-width="2"/>
  <rect x="22" y="1" width="112" height="7" rx="3.500" fill="#18317F" stroke="#1D2440" stroke-width="2"/>
</svg>"""


def hoja_sudoku() -> str:
    """Un pedazo de hoja de cuadernillo con un sudoku empezado: lo impreso en tinta, lo del jugador en azul."""
    celdas = [("5", 0), ("", 0), ("8", 1), ("", 0), ("2", 1), ("3", 0), ("", 0), ("9", 0), ("", 0), ("7", 0), ("4", 1), ("", 0),
              ("1", 0), ("", 0), ("6", 0), ("5", 1), ("9", 1), ("", 0), ("", 0), ("2", 0)]
    return '<div class="hoja-su">' + "".join(
        f'<span class="{"mio" if mio else ""}">{v}</span>' for v, mio in celdas) + "</div>"


def tira_sopa() -> str:
    filas = ["MANGOSA", "ELUCUMA", "TPERALR", "ARAUVAS"]
    marcas = {(0, 0): "ini", (0, 1): "med", (0, 2): "med", (0, 3): "med", (0, 4): "fin", (2, 1): "ini b", (2, 2): "med b", (2, 3): "med b", (2, 4): "fin b",
              (3, 3): "ini c", (3, 4): "med c", (3, 5): "med c", (3, 6): "fin c"}
    return '<div class="hoja-so">' + "".join(
        f'<span class="{marcas.get((f, c), "")}">{letra}</span>' for f, fila in enumerate(filas) for c, letra in enumerate(fila)) + "</div>"


ESTILO_DESTACADA = f"""
.lienzo {{ width: 1024px; height: 500px; position: relative; overflow: hidden; }}
.centro {{ position: absolute; inset: 0; display: grid; place-items: center; }}
.suelto {{ position: absolute; }}
.hoja {{ position: absolute; background: {HOJA}; border-radius: 10px;
  box-shadow: 0 1px 2px rgba(64,44,20,.18), 0 14px 26px -8px rgba(64,44,20,.42); }}
.hoja-su {{ display: grid; grid-template-columns: repeat(4, 54px); width: max-content; border: 3px solid {TINTA}; border-radius: 8px; overflow: hidden; }}
.hoja-su span {{ height: 54px; display: grid; place-items: center; font: 700 31px Atkinson, Arial, sans-serif; color: {TINTA};
  border-right: 1.5px solid rgba(29,36,64,.3); border-bottom: 1.5px solid rgba(29,36,64,.3); background: #F5EFE1; }}
.hoja-su span.mio {{ color: {ESFERO}; background: {HOJA}; }}
.hoja-su span:empty {{ background: {HOJA}; }}
.hoja-su span:nth-child(4n+2) {{ border-right: 3px solid {TINTA}; }}
.hoja-su span:nth-child(n+9):nth-child(-n+12) {{ border-bottom: 3px solid {TINTA}; }}
.hoja-so {{ display: grid; grid-template-columns: repeat(7, 38px); width: max-content; }}
.hoja-so span {{ height: 40px; display: grid; place-items: center; font: 700 25px Atkinson, Arial, sans-serif; color: {TINTA}; }}
.hoja-so .ini, .hoja-so .med, .hoja-so .fin {{ background: linear-gradient({RESALTADOR}, {RESALTADOR}) center / 100% 30px no-repeat; }}
.hoja-so .ini {{ border-radius: 20px 0 0 20px; }} .hoja-so .fin {{ border-radius: 0 20px 20px 0; }}
.hoja-so .b {{ background-image: linear-gradient(#A9E4B8, #A9E4B8); }} .hoja-so .c {{ background-image: linear-gradient(#FFBFD0, #FFBFD0); }}
.pano {{ position: absolute; border-radius: 30px;
  box-shadow: inset 0 3px 14px rgba(0,0,0,.45), inset 0 0 0 1.5px rgba(0,0,0,.25), 0 1px 0 rgba(255,255,255,.6), 0 16px 28px -10px rgba(64,44,20,.5); }}
.pano::before {{ content: ''; position: absolute; inset: 11px; border-radius: 21px; border: 2px dashed rgba(255,255,255,.22); }}
.costura {{ position: absolute; inset: 14px; border-radius: 26px; border: 2.5px dashed rgba(255,255,255,.2); }}
.b .logo .palabra {{ color: #FFF9EC; text-shadow: 0 3px 0 rgba(0,0,0,.18), 0 10px 22px rgba(0,0,0,.3); }}
.sombra-borde {{ position: absolute; inset: 0; box-shadow: inset 0 0 110px rgba(0,0,0,.42); pointer-events: none; }}
"""


def destacada_a(d: dict) -> str:
    """La mesa servida: el logo sobre el mantel y, a los lados, la hoja del cuadernillo y el tapete con fichas."""
    return f"""<div class="lienzo mantel a">
  <div class="hoja" style="left:-46px;top:-40px;width:262px;height:330px;transform:rotate(-7deg);padding:66px 0 0 34px">{hoja_sudoku()}</div>
  <div class="hoja" style="left:-30px;top:330px;width:330px;height:230px;transform:rotate(5deg);padding:26px 0 0 44px">{tira_sopa()}</div>
  <div class="pano tapete" style="left:800px;top:-50px;width:300px;height:420px;transform:rotate(6deg)"></div>
  {ficha(d, 'pajaro', 838, 34, 78, 6)}{ficha(d, 'mango', 922, 44, 78, 6)}
  {ficha(d, 'sol', 826, 136, 78, 6)}{ficha(d, 'cafe', 910, 146, 78, 6)}
  {ficha(d, 'mango', 868, 236, 78, 9)}
  <div class="suelto" style="left:716px;top:356px">{POCILLO_ARRIBA}</div>
  <div class="suelto" style="left:336px;top:404px;transform:rotate(-4deg)">{ESFERO_ARRIBA}</div>
  <div class="centro" style="padding-bottom:40px;padding-right:14px"><div style="--w:132px">{LOGO}</div></div>
</div>"""


def destacada_b(d: dict) -> str:
    """Sobre el tapete: el mismo verde del ícono, la ficha de la R con la palabra en marfil y fichas sueltas alrededor."""
    return f"""<div class="b"><div class="lienzo tapete">
  <div class="costura"></div>
  {ficha(d, 'mango', 52, 48, 92, -9)}{ficha(d, 'pajaro', 150, 30, 92, 5)}
  {ficha(d, 'sol', 40, 338, 92, 7)}{ficha(d, 'cafe', 138, 356, 92, -5)}
  {ficha(d, 'flor', 792, 28, 92, -6)}{ficha(d, 'arepa', 890, 50, 92, 8)}
  {ficha(d, 'sombrero', 800, 352, 92, 6)}{ficha(d, 'mango', 894, 334, 92, -7)}
  <div class="sombra-borde"></div>
  <div class="centro" style="padding-bottom:20px"><div style="--w:168px;--sombra:rgba(0,0,0,.45)">{LOGO}</div></div>
</div></div>"""


def hacer_destacadas(nav, base: str) -> None:
    print("Imagen destacada (1024×500):")
    ctx, pagina = pagina_suelta(nav, base, 1024, 500)
    d = dibujos(pagina, base)
    for letra, armar in (("A", destacada_a), ("B", destacada_b)):
        pintar(pagina, f'<!doctype html><meta charset="utf-8"><style>{estilo_comun(base)}{ESTILO_DESTACADA}</style>{armar(d)}')
        guardar(pagina, SALIDA / f"destacada-{letra}.png", recorte={"x": 0, "y": 0, "width": 1024, "height": 500})
    ctx.close()


def hacer_icono(nav, base: str) -> None:
    """El ícono de la app para la tienda: cuadrado, a sangre, sin esquinas redondas ni sombra por fuera.
    Google le pone su máscara (esquinas del 20 %) y su sombra. La ficha ocupa el 54 % del ancho, bien adentro."""
    print("Ícono de la tienda (512×512):")
    ctx, pagina = pagina_suelta(nav, base, 512, 512)
    pintar(pagina, f"""<!doctype html><meta charset="utf-8"><style>{estilo_comun(base)}
.icono {{ width: 512px; height: 512px; display: grid; place-items: center; overflow: hidden;
  background: url("{RUIDO}"), radial-gradient(circle at 50% 36%, #3F8A69, #2E6E52 58%, #215340); }}
.icono .ficha-r {{ margin-top: calc(var(--w) * -.07); }}
</style><div class="icono"><div style="--w:{512 * 0.54}px;--sombra:rgba(0,0,0,.45)"><div class="ficha-r"><span class="raya"></span><span class="r">R</span></div></div></div>""")
    guardar(pagina, SALIDA / "icono-512.png", recorte={"x": 0, "y": 0, "width": 512, "height": 512}, con_alfa=True)
    ctx.close()



def miniatura(ruta: Path, ancho: int) -> str:
    """La imagen reducida, lista para ponerla dentro de la hoja de revisión."""
    import base64
    import io
    img = Image.open(ruta).convert("RGB")
    img = img.resize((ancho, round(img.height * ancho / img.width)), Image.LANCZOS)
    memoria = io.BytesIO()
    img.save(memoria, format="PNG")
    return "data:image/png;base64," + base64.b64encode(memoria.getvalue()).decode()


ESTILO_VISTA = f"""
.hoja-vista {{ width: 1800px; padding: 44px 48px 52px; background: #fff; font-family: Atkinson, Arial, sans-serif; color: {TINTA}; }}
h1 {{ font: 700 36px Fraunces, Georgia, serif; font-variation-settings: 'SOFT' 100; margin: 0 0 6px; }}
.sub {{ font-size: 20px; margin: 0 0 30px; color: #4A5170; }}
h2 {{ font: 600 24px Atkinson, Arial, sans-serif; margin: 34px 0 14px; }}
h2 b {{ display: inline-grid; place-items: center; width: 38px; height: 38px; border-radius: 50%; background: {ESFERO}; color: #fff; margin-right: 10px; font-size: 22px; }}
.fila {{ display: flex; gap: 26px; align-items: flex-start; flex-wrap: wrap; }}
figure {{ margin: 0; }}
figure img {{ display: block; border: 1.5px solid #D9CFBA; }}
figcaption {{ font-size: 17px; color: #4A5170; margin-top: 8px; max-width: 420px; }}
figcaption b {{ color: {TINTA}; }}
.recorte {{ position: relative; overflow: hidden; border: 1.5px solid #D9CFBA; }}
.recorte img {{ position: absolute; top: 0; height: 100%; border: 0; max-width: none; }}
.mascara {{ border-radius: 20%; box-shadow: 0 4px 10px rgba(0,0,0,.28); border: 0 !important; }}
.oscuro {{ background: #1F1F1F; padding: 22px; border-radius: 14px; }}
.claro {{ background: #F3F3F3; padding: 22px; border-radius: 14px; }}
"""


def hacer_vistas(nav, base: str) -> None:
    """Hojas para revisar a ojo: las destacadas (con los recortes que hace Google) y el ícono; el teléfono; la tablet."""
    print("Hojas para revisar:")
    ctx, pagina = pagina_suelta(nav, base, 1800, 1000)
    cabeza = f'<!doctype html><meta charset="utf-8"><style>{estilo_comun(base)}{ESTILO_VISTA}</style>'

    def destacada(letra: str, nota: str) -> str:
        img = miniatura(SALIDA / f"destacada-{letra}.png", 1024)
        # Google la muestra entera o recortada por los lados: aquí, a 16:9, a 4:3 y cuadrada
        recortes = "".join(
            f'<figure><div class="recorte" style="width:{round(220 * r)}px;height:220px">'
            f'<img src="{img}" style="left:{round((220 * r - 220 * 1024 / 500) / 2)}px"></div><figcaption>Recortada a {n}</figcaption></figure>'
            for r, n in ((16 / 9, "16:9"), (4 / 3, "4:3"), (1, "un cuadro")))
        return (f'<h2><b>{letra}</b> {nota}</h2><div class="fila"><figure><img src="{img}" width="1024"><figcaption>Tamaño real, 1024×500</figcaption></figure></div>'
                f'<div class="fila" style="margin-top:18px">{recortes}</div>')

    icono = miniatura(SALIDA / "icono-512.png", 512)
    pintar(pagina, cabeza + f"""<div class="hoja-vista">
<h1>Ratico en Google Play: imagen destacada e ícono</h1>
<p class="sub">Dos propuestas de imagen destacada para escoger. Debajo de cada una, cómo queda si Google la recorta por los lados.</p>
{destacada("A", "La mesa servida: el logo sobre el mantel, con la hoja, el tapete, el esfero y el pocillo")}
{destacada("B", "Sobre el tapete: el mismo verde del ícono, con fichas sueltas")}
<h2>Ícono de la tienda</h2>
<div class="fila">
  <figure><img src="{icono}" width="300"><figcaption><b>Como se entrega:</b> 512×512, cuadrado y a sangre</figcaption></figure>
  <figure><div class="claro"><img class="mascara" src="{icono}" width="256"></div><figcaption>Con la máscara y la sombra que pone Google</figcaption></figure>
  <figure><div class="oscuro"><img class="mascara" src="{icono}" width="256"></div><figcaption>Sobre fondo oscuro</figcaption></figure>
  <figure><div class="claro" style="display:flex;gap:18px;align-items:center"><img class="mascara" src="{icono}" width="96"><img class="mascara" src="{icono}" width="56"><img class="mascara" src="{icono}" width="36"></div><figcaption>En pequeño: 96, 56 y 36 px</figcaption></figure>
</div></div>""")
    pagina.locator(".hoja-vista").screenshot(path=str(SALIDA / "vista.png"))
    print("   vista.png")

    def capturas(carpeta: str, ancho: int, titulo: str, sub: str, salida: str, mas: str = "") -> None:
        figuras = "".join(
            f'<figure><img src="{miniatura(a, ancho)}" width="{ancho}"><figcaption><b>{a.stem[:2]}</b> {a.stem[3:].replace("-", " ")}</figcaption></figure>'
            for a in sorted((SALIDA / carpeta).glob("*.png")))
        pintar(pagina, cabeza + f'<div class="hoja-vista"><h1>{titulo}</h1><p class="sub">{sub}</p><div class="fila">{figuras}</div>{mas}</div>')
        pagina.locator(".hoja-vista").screenshot(path=str(SALIDA / salida))
        print("  ", salida)

    otra = SALIDA / "alternativas" / "telefono-01-portada-sin-lema.png"
    mas = (f'<h2>Alternativa para la portada</h2><div class="fila"><figure><img src="{miniatura(otra, 400)}" width="400">'
           '<figcaption>La misma portada sin las dos líneas que dicen «sin anuncios» y «sin publicidad» (se ocultan solo para la captura)</figcaption></figure></div>') if otra.exists() else ""
    capturas("telefono", 400, "Ratico en Google Play: capturas de teléfono",
             "1080×1920 (9:16). Salen de la app de verdad, sin texto agregado. El avance que se ve es de demostración. La 04 se toma en un celular un poco más ancho, donde la sopa cabe entera.", "vista-telefono.png", mas)
    capturas("tablet", 840, "Ratico en Google Play: capturas de tablet, acostadas",
             "2560×1440 (16:9). Sirven para los espacios de 7 y de 10 pulgadas.", "vista-tablet.png")
    ctx.close()


# ---------------------------------------------------------------- principal

def main() -> None:
    que = set(sys.argv[1:]) or {"capturas", "destacada", "icono", "vista"}
    SALIDA.mkdir(parents=True, exist_ok=True)
    proceso, base = servir()
    try:
        with sync_playwright() as p:
            nav = p.chromium.launch()
            if "capturas" in que or "telefono" in que:
                capturas_telefono(nav, base)
            if "capturas" in que or "tablet" in que:
                capturas_tablet(nav, base)
            if "destacada" in que:
                hacer_destacadas(nav, base)
            if "icono" in que:
                hacer_icono(nav, base)
            if "vista" in que:
                hacer_vistas(nav, base)
            nav.close()
    finally:
        cerrar(proceso)


if __name__ == "__main__":
    main()

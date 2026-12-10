"""Prueba las pantallas de la app como si fuera un Android (Pixel 7) y deja capturas.

Antes hay que servir la app (desde cualquier carpeta):
  python -m http.server 8180 --bind 127.0.0.1 --directory "<ruta>/Ratico/app"
Luego, desde la carpeta Ratico:
  python herramientas/probar_pantallas.py

Juega y termina un sudoku fácil, el nivel 1 del solitario y la sopa fácil 1; prueba deshacer y pista
en cada juego, el cambio de letra, el botón «atrás», que abra sin internet, que no haya errores
ni pedidos a otros servidores, y que nada se salga de la pantalla ni quede cortado.

Al final recorre el solitario con la pantalla acostada (tableta 1280 x 800 y celular 915 x 412):
niveles 1, 20 y 30, con la bandeja llena del 30. Ahí el tapete va a todo lo alto y la bandeja
y los botones van al lado. Esas capturas quedan en capturas/tablet/ con el nombre «acostada-…».

Y también el sudoku y la sopa acostados, en las mismas dos pantallas, con letra «Grande» y «Muy grande»:
la hoja va a todo lo alto y el teclado o la lista de palabras van en una columna al lado. Se juega un
sudoku completo y las sopas fácil y difícil. Capturas: capturas/tablet/acostada-sudoku-… y acostada-sopa-….

Por último, los niveles sin fin (los que crea el motor después de los que vienen hechos): se terminan el
sudoku fácil 31, el tablero de fichas 31 y la sopa fácil 21, cada uno retomado a medias, y la pantalla final
ofrece el 32, el 32 y el 22. Y la lista de niveles por hojas de 20, con avance puesto a mano hasta el 80 y
hasta el 300. Con letra «Grande» y «Muy grande», parada y acostada. Capturas: 30-sinfin-… y tablet/acostada-sinfin-….

Y el perfil «Android con franjas»: dentro de la app de Android la página pasa por debajo del reloj (24 px arriba)
y de la barra de gestos (24 px abajo). Con esas franjas puestas, en un celular de 411 x 914 parado y 914 x 411
acostado, los tres juegos con letra «Grande» y «Muy grande»: la pantalla no rueda y todos los botones quedan
dentro de la pantalla y fuera de las franjas. También sin franjas en 914 x 363, que es lo que ve un Android viejo
(ahí las franjas quedan por fuera de la página). Capturas: 40-franjas-… y tablet/acostada-franjas-….
"""
import json
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

# Si la app se sirve en otro puerto: RATICO_BASE=http://127.0.0.1:8182/ python herramientas/probar_pantallas.py
BASE = os.environ.get("RATICO_BASE", "http://127.0.0.1:8180/")
RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "app" / "datos"
CAPTURAS = RAIZ / "herramientas" / "pruebas" / "capturas"
CAPTURAS_TABLET = CAPTURAS / "tablet"  # las de pantalla acostada; estas no se borran en cada corrida

sudoku = json.loads((DATOS / "sudoku.json").read_text(encoding="utf-8"))
solitario = json.loads((DATOS / "solitario.json").read_text(encoding="utf-8"))
sopa = json.loads((DATOS / "sopa.json").read_text(encoding="utf-8"))

fallas: list[str] = []
hechas = 0


def comprobar(condicion: bool, que: str) -> None:
    global hechas
    hechas += 1
    if not condicion:
        fallas.append(que)
        print("  FALLA:", que)


REVISION = """
() => {
  const problemas = [];
  const ancho = window.innerWidth;
  if (document.documentElement.scrollWidth > ancho + 1) problemas.push('la página se sale a lo ancho: ' + document.documentElement.scrollWidth);
  for (const el of document.querySelectorAll('button, .aviso, h1, h2, p, li, .so-palabra')) {
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    const quien = (el.getAttribute('data-accion') || el.className || el.tagName) + ' «' + (el.textContent || '').trim().slice(0, 30) + '»';
    if (r.left < -1 || r.right > ancho + 1) problemas.push('se sale de la pantalla: ' + quien);
    if (el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).overflow !== 'visible') problemas.push('texto cortado: ' + quien);
    if (el.tagName === 'BUTTON') {
      const esCasilla = el.matches('.su-casilla, .so-celda, .ficha');
      if (!esCasilla && r.height < 55.5) problemas.push('botón bajito (' + Math.round(r.height) + ' px): ' + quien);
      if (!esCasilla && el.scrollWidth > el.clientWidth + 2) problemas.push('texto que no cabe en el botón: ' + quien);
      for (const hijo of el.querySelectorAll('span, svg')) {
        const h = hijo.getBoundingClientRect();
        if (h.width && (h.left < r.left - 1 || h.right > r.right + 1 || h.top < r.top - 1 || h.bottom > r.bottom + 1)) { problemas.push('algo se sale del botón: ' + quien); break; }
      }
      const t = el.querySelector('.boton-texto');
      if (t && t.scrollWidth > t.clientWidth + 2) problemas.push('palabra cortada en el botón: ' + quien);
    }
  }
  // letra mínima: 20 px en el texto normal (las anotaciones a lápiz y el rótulo del sello son dibujo)
  for (const el of document.querySelectorAll('p, li, h1, h2, .boton-texto, .tarjeta-detalle, .tarjeta-nombre, .dif-linea')) {
    const r = el.getBoundingClientRect();
    if (!r.width) continue;
    const px = parseFloat(getComputedStyle(el).fontSize);
    if (px < 19.9) problemas.push('letra pequeña (' + px + ' px): «' + (el.textContent || '').trim().slice(0, 30) + '»');
  }
  return [...new Set(problemas)];
}
"""


def revisar(pagina, donde: str) -> None:
    for problema in pagina.evaluate(REVISION):
        comprobar(False, f"[{donde}] {problema}")
    comprobar(True, f"[{donde}] revisada")


def captura(pagina, nombre: str, revisar_tambien: bool = True) -> None:
    pagina.wait_for_timeout(350)
    pagina.screenshot(path=str(CAPTURAS / f"{nombre}.png"), full_page=True)
    print("  captura:", nombre)
    if revisar_tambien:
        revisar(pagina, nombre)


def texto_aviso(pagina) -> str:
    return pagina.locator(".aviso").inner_text().strip()


def tocar(pagina, selector: str) -> None:
    pagina.locator(selector).first.click()


def jugar(pagina, sufijo: str = "", tamano: str = "grande") -> None:
    # ---------- Inicio ----------
    pagina.goto(BASE)
    pagina.wait_for_selector(".tarjeta")
    comprobar(pagina.title() == "Ratico", "el título de la página es Ratico")
    comprobar(pagina.locator(".portada h1").inner_text() == "Ratico", "la portada dice Ratico")
    comprobar(pagina.locator(".tarjeta").count() == 3, "hay tres juegos en el inicio")
    comprobar(pagina.locator("[data-accion=seguir]").count() == 0, "sin partida a medias no aparece «Seguir donde iba»")
    if tamano == "muy-grande":
        tocar(pagina, "[data-accion=ajustes]")
        tocar(pagina, "[data-letra=muy-grande]")
        comprobar(pagina.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)") >= 24, "«Muy grande» sube la letra a 24 px")
        captura(pagina, f"ajustes{sufijo}")
        tocar(pagina, "[data-accion=volver]")
        pagina.wait_for_selector(".tarjeta")
    captura(pagina, f"01-inicio{sufijo}")

    # ---------- Sudoku fácil ----------
    tocar(pagina, "[data-juego=sudoku]")
    pagina.wait_for_selector("[data-dificultad=facil]")
    captura(pagina, f"02-sudoku-dificultad{sufijo}")
    tocar(pagina, "[data-dificultad=facil]")
    pagina.wait_for_selector(".su-tablero")
    nivel = sudoku["facil"][0]
    tablero, solucion = nivel["tablero"], nivel["solucion"]
    vacias = [i for i, v in enumerate(tablero) if v == "0"]
    comprobar(pagina.locator(".su-casilla.fija").count() == 81 - len(vacias), "las casillas del tablero vienen marcadas como fijas")

    # un número que choca se marca con suavidad, y deshacer lo quita
    primera = vacias[0]
    fila = primera // 9
    repetido = next(v for v in tablero[fila * 9:fila * 9 + 9] if v != "0")
    tocar(pagina, f"[data-casilla='{primera}']")
    tocar(pagina, f"[data-num='{repetido}']")
    comprobar(pagina.locator(".su-casilla.choca").count() >= 2, "el número repetido se marca")
    comprobar("Ya hay otro" in texto_aviso(pagina), "el aviso del número repetido es amable")
    tocar(pagina, "[data-accion=deshacer]")
    comprobar(pagina.locator(f"[data-casilla='{primera}'] .su-num").count() == 0, "sudoku: deshacer quita el número")
    comprobar(pagina.locator(".su-casilla.choca").count() == 0, "sudoku: ya no hay números marcados")

    # lápiz
    tocar(pagina, f"[data-casilla='{primera}']")
    tocar(pagina, "[data-accion=lapiz]")
    tocar(pagina, "[data-num='2']")
    tocar(pagina, "[data-num='7']")
    comprobar(pagina.locator(f"[data-casilla='{primera}'] .su-notas").count() == 1, "sudoku: el lápiz anota en pequeño")
    tocar(pagina, "[data-accion=lapiz]")

    # pista
    tocar(pagina, "[data-accion=pista]")
    comprobar(pagina.locator(".su-casilla.con-pista").count() == 1, "sudoku: la pista ilumina una casilla")
    comprobar(len(texto_aviso(pagina)) > 10, "sudoku: la pista trae su texto")

    # medio tablero y captura
    for i in vacias[: len(vacias) // 2]:
        tocar(pagina, f"[data-casilla='{i}']")
        tocar(pagina, f"[data-num='{solucion[i]}']")
    tocar(pagina, "[data-accion=lapiz]")
    for i in vacias[len(vacias) // 2: len(vacias) // 2 + 3]:
        tocar(pagina, f"[data-casilla='{i}']")
        for n in sorted({solucion[i], "1", "9"}):
            tocar(pagina, f"[data-num='{n}']")
    tocar(pagina, "[data-accion=lapiz]")
    tocar(pagina, f"[data-casilla='{vacias[2]}']")
    captura(pagina, f"03-sudoku-a-medias{sufijo}")
    tocar(pagina, "[data-accion=pista]")
    captura(pagina, f"04-sudoku-pista{sufijo}")

    # salir y volver: la partida se guarda sola y aparece «Seguir donde iba»
    pagina.go_back()
    pagina.go_back()
    pagina.wait_for_selector(".tarjeta")
    comprobar(pagina.locator("[data-accion=seguir]").count() == 1, "aparece «Seguir donde iba» con el sudoku a medias")
    captura(pagina, f"05-inicio-con-partida{sufijo}")
    tocar(pagina, "[data-accion=seguir]")
    pagina.wait_for_selector(".su-tablero")
    comprobar(pagina.locator(f"[data-casilla='{vacias[0]}'] .su-num").inner_text() == solucion[vacias[0]], "el sudoku se retoma donde iba")

    for i in vacias[len(vacias) // 2:]:
        tocar(pagina, f"[data-casilla='{i}']")
        tocar(pagina, f"[data-num='{solucion[i]}']")
    pagina.wait_for_selector(".fin-mensaje")
    comprobar(len(pagina.locator(".fin-mensaje").inner_text()) > 3, "sudoku: aparece el mensaje de fin")
    comprobar("Lo terminaste en" in pagina.locator(".fin-detalle").inner_text(), "sudoku: aparece el detalle de fin")
    comprobar(pagina.locator(".fin-sellos .album-fila").count() >= 1, "sudoku: muestra el sello nuevo")
    captura(pagina, f"06-fin-sudoku{sufijo}")
    tocar(pagina, "[data-accion=siguiente]")
    pagina.wait_for_selector(".su-tablero")
    comprobar("Nivel 2" in pagina.locator(".barra-titulo p").inner_text(), "«Siguiente nivel» abre el nivel 2")
    pagina.go_back()  # atrás desde el juego: vuelve a la pantalla anterior (aquí, el inicio), no cierra la app
    pagina.wait_for_selector(".tarjeta")
    tocar(pagina, "[data-juego=sudoku]")
    pagina.wait_for_selector("[data-dificultad=facil]")
    comprobar("Vas en el nivel 2" in pagina.locator("[data-dificultad=facil]").inner_text(), "la dificultad muestra el nivel que sigue")
    comprobar(" de 30" not in pagina.locator("[data-dificultad=facil]").inner_text(), "la dificultad ya no dice «de 30»: los niveles no se acaban")
    tocar(pagina, "[data-niveles=facil]")
    pagina.wait_for_selector(".niveles")
    comprobar(pagina.locator(".nivel.hecho").count() == 1, "la lista marca el nivel terminado")
    captura(pagina, f"07-sudoku-niveles{sufijo}")
    pagina.go_back()
    pagina.go_back()
    pagina.wait_for_selector(".tarjeta")

    # ---------- Solitario nivel 1 ----------
    tocar(pagina, "[data-juego=solitario]")
    pagina.wait_for_selector("[data-accion=jugar]")
    captura(pagina, f"08-solitario-entrada{sufijo}")
    tocar(pagina, "[data-accion=jugar]")
    pagina.wait_for_selector(".mesa .ficha")
    n1 = solitario[0]
    pasos = n1["solucion"]
    total = len(n1["fichas"])
    comprobar(pagina.locator(".mesa .ficha").count() == total, "solitario: están todas las fichas")
    comprobar(pagina.locator(".hueco").count() == n1["bandeja"], "solitario: la bandeja muestra sus espacios")
    tocar(pagina, f"[data-id='{pasos[0]}']")
    comprobar(pagina.locator(".ficha-bandeja").count() == 1, "solitario: la ficha pasa a la bandeja")
    captura(pagina, f"09-solitario-a-medias{sufijo}")
    tocar(pagina, "[data-accion=deshacer]")
    comprobar(pagina.locator(".mesa .ficha").count() == total and pagina.locator(".ficha-bandeja").count() == 0, "solitario: deshacer devuelve la ficha")
    tocar(pagina, "[data-accion=pista]")
    comprobar(pagina.locator(".ficha.con-pista").count() == 1, "solitario: la pista ilumina una ficha")
    captura(pagina, f"10-solitario-pista{sufijo}")
    tocar(pagina, f"[data-id='{pasos[0]}']")
    tocar(pagina, "[data-accion=reiniciar]")
    comprobar(pagina.locator(".mesa .ficha").count() == total, "solitario: volver a empezar deja todas las fichas")
    tocar(pagina, "[data-accion=deshacer]")
    comprobar(pagina.locator(".ficha-bandeja").count() == 1, "solitario: volver a empezar también se deshace")
    tocar(pagina, "[data-accion=deshacer]")
    for paso in pasos:
        tocar(pagina, f"[data-id='{paso}']")
    pagina.wait_for_selector(".fin-mensaje")
    comprobar(len(pagina.locator(".fin-mensaje").inner_text()) > 3, "solitario: aparece el mensaje de fin")
    captura(pagina, f"11-fin-solitario{sufijo}")
    tocar(pagina, "[data-accion=inicio]")
    pagina.wait_for_selector(".tarjeta")

    # ---------- Sopa fácil 1 ----------
    tocar(pagina, "[data-juego=sopa]")
    pagina.wait_for_selector("[data-dificultad=facil]")
    captura(pagina, f"12-sopa-dificultad{sufijo}")
    tocar(pagina, "[data-dificultad=facil]")
    pagina.wait_for_selector(".so-cuadricula")
    s1 = sopa["facil"][0]
    celda = lambda c: f"[data-celda='{c[0]},{c[1]}']"
    p0 = s1["palabras"][0]
    tocar(pagina, celda(p0["celdas"][0]))
    comprobar(pagina.locator(".so-celda.primera").count() == 1, "sopa: la primera letra queda marcada")
    tocar(pagina, celda(p0["celdas"][0]))
    comprobar(pagina.locator(".so-celda.primera").count() == 0, "sopa: tocarla otra vez la desmarca")
    # un intento que no es palabra: la marca se suelta sin regaño
    tocar(pagina, celda(p0["celdas"][0]))
    tocar(pagina, celda(p0["celdas"][1]))
    comprobar(pagina.locator(".so-celda.primera").count() == 0, "sopa: si no es palabra, la marca se suelta")
    comprobar("Prueba otra vez" in texto_aviso(pagina), "sopa: el aviso del intento fallido es amable")
    # acierto
    tocar(pagina, celda(p0["celdas"][0]))
    tocar(pagina, celda(p0["celdas"][-1]))
    comprobar(pagina.locator(".so-palabra.hallada").count() == 1, "sopa: la palabra queda tachada en la lista")
    comprobar(pagina.locator(".so-trazos line").count() == 1, "sopa: la palabra queda resaltada en la cuadrícula")
    tocar(pagina, "[data-accion=deshacer]")
    comprobar(pagina.locator(".so-palabra.hallada").count() == 0, "sopa: deshacer devuelve la palabra a la lista")
    tocar(pagina, "[data-accion=pista]")
    comprobar(pagina.locator(".so-celda.con-pista").count() == 1, "sopa: la pista ilumina una letra")
    captura(pagina, f"13-sopa-pista{sufijo}")
    for k, palabra in enumerate(s1["palabras"]):
        tocar(pagina, celda(palabra["celdas"][0]))
        if k == 3:
            captura(pagina, f"14-sopa-a-medias{sufijo}")
        tocar(pagina, celda(palabra["celdas"][-1]))
    pagina.wait_for_selector(".fin-mensaje")
    comprobar(len(pagina.locator(".fin-mensaje").inner_text()) > 3, "sopa: aparece el mensaje de fin")
    comprobar(pagina.locator("[data-sello=los-tres]").count() == 1, "al terminar los tres juegos llega el sello «De todo un poco»")
    captura(pagina, f"15-fin-sopa{sufijo}")
    tocar(pagina, "[data-accion=inicio]")
    pagina.wait_for_selector(".tarjeta")

    # ---------- Sopa difícil (la más apretada) ----------
    pagina.goto(BASE + "#/sopa/dificil/1")
    pagina.wait_for_selector(".so-cuadricula")
    d1 = sopa["dificil"][0]
    for palabra in d1["palabras"][:4]:
        tocar(pagina, celda(palabra["celdas"][0]))
        tocar(pagina, celda(palabra["celdas"][-1]))
    comprobar(pagina.locator(".so-palabra.hallada").count() == 4, "sopa difícil: encuentra palabras en diagonal y al revés")
    captura(pagina, f"16-sopa-dificil{sufijo}")
    pagina.go_back()
    pagina.wait_for_selector(".tarjeta")
    comprobar(True, "atrás desde un juego abierto directo vuelve al inicio")

    # ---------- Solitario nivel 30 y bandeja llena ----------
    tocar(pagina, "[data-juego=solitario]")
    pagina.wait_for_selector(".niveles")
    comprobar(pagina.locator(".hoja-rotulo").inner_text() == "Niveles 1 a 20", "solitario: la lista abre en la hoja del 1 al 20")
    tocar(pagina, "[data-accion=hoja-siguiente]")  # el 30 queda en la segunda hoja (21 a 40)
    tocar(pagina, "[data-nivel='30']")
    pagina.wait_for_selector(".mesa .ficha")
    n30 = solitario[29]
    comprobar(pagina.locator(".mesa .ficha").count() == len(n30["fichas"]), "solitario 30: están todas las fichas")
    comprobar(pagina.locator(".ficha.tapada").count() > 0, "solitario 30: las fichas tapadas se ven distintas")
    captura(pagina, f"17-solitario-nivel-30{sufijo}")
    # una ficha tapada no se deja tocar: avisa con calma
    pagina.locator(".ficha.tapada").first.dispatch_event("click")
    comprobar("otra encima" in texto_aviso(pagina), "solitario: tocar una ficha tapada avisa sin regaño")
    # se llena la bandeja con fichas distintas
    vistos: set[str] = set()
    for _ in range(12):
        if pagina.locator(".trabada:not([hidden])").count():
            break
        for ficha in pagina.locator(".ficha:not(.tapada)").all():
            tipo = ficha.get_attribute("data-tipo")
            if tipo not in vistos:
                vistos.add(tipo)
                ficha.click()
                break
    comprobar(pagina.locator(".trabada:not([hidden])").count() == 1, "solitario: con la bandeja llena aparece el aviso amable")
    captura(pagina, f"18-solitario-bandeja-llena{sufijo}")
    tocar(pagina, "[data-accion=deshacer-trabada]")
    comprobar(pagina.locator(".trabada:not([hidden])").count() == 0, "solitario: el botón grande «Deshacer» destraba")
    for paso in n30["solucion"][:24]:
        pass  # (la solución completa del 30 se prueba en probar_logica.js)
    pagina.go_back()
    pagina.go_back()
    pagina.wait_for_selector(".tarjeta")

    # ---------- Sellos y Ajustes ----------
    tocar(pagina, "[data-accion=sellos]")
    pagina.wait_for_selector(".album")
    comprobar(pagina.locator(".album-fila").count() == 9, "el álbum tiene los 9 sellos")
    comprobar(pagina.locator(".album-fila.ganado").count() >= 2, "los sellos ganados aparecen pegados")
    comprobar(pagina.locator(".album-fila.falta").count() >= 1, "los que faltan aparecen en silueta")
    captura(pagina, f"19-sellos{sufijo}")
    pagina.go_back()
    tocar(pagina, "[data-accion=ajustes]")
    pagina.wait_for_selector(".ajustes")
    comprobar("no tiene publicidad" in pagina.locator(".nota-promesa").inner_text(), "Ajustes dice que no hay publicidad ni envío de datos")
    tocar(pagina, "[data-sonido=no]")
    comprobar(pagina.locator("[data-sonido=no]").get_attribute("aria-pressed") == "true", "el sonido se apaga")
    tocar(pagina, "[data-sonido=si]")
    captura(pagina, f"20-ajustes{sufijo}")
    tocar(pagina, "[data-accion=empezar-de-cero]")
    comprobar(pagina.locator(".confirmar").count() == 1, "«Empezar de cero» pide confirmar dentro de la pantalla")
    captura(pagina, f"21-ajustes-confirmar{sufijo}")
    tocar(pagina, "[data-accion=no-borrar]")
    comprobar(pagina.locator(".confirmar").count() == 0, "decir que no deja todo como está")


MEDIDAS_ACOSTADA = """
() => {
  const caja = (s) => { const e = document.querySelector(s); return e ? e.getBoundingClientRect() : null; };
  const zona = caja('.zona-mesa'), mesa = caja('.mesa'), bandeja = caja('.bandeja-caja'), acciones = caja('.acciones');
  const fichas = [...document.querySelectorAll('.mesa .ficha')].map((f) => f.getBoundingClientRect());
  const huecos = [...document.querySelectorAll('.hueco')].map((f) => f.getBoundingClientRect());
  const botones = [...document.querySelectorAll('.juego-solitario > .acciones .boton, [data-accion=volver]')].map((f) => f.getBoundingClientRect());
  const alto = window.innerHeight, ancho = window.innerWidth;
  const dentro = (r) => r.top >= -1 && r.left >= -1 && r.bottom <= alto + 1 && r.right <= ancho + 1;
  return {
    ficha: fichas[0].width, fichaAlto: fichas[0].height,
    hueco: huecos[0].width,
    zonaAlto: zona.height, alto,
    alLado: bandeja.left >= zona.right - 1 && acciones.left >= zona.right - 1,
    mesaDentro: mesa.top >= zona.top + 4 && mesa.bottom <= zona.bottom - 4 && mesa.left >= zona.left + 4 && mesa.right <= zona.right - 4,
    fichasDentro: fichas.every((r) => r.top >= zona.top && r.bottom <= zona.bottom && r.left >= zona.left && r.right <= zona.right),
    todoALaVista: dentro(bandeja) && dentro(acciones) && dentro(zona) && huecos.every(dentro) && botones.every(dentro),
    sinRodar: document.documentElement.scrollHeight <= alto + 1,
  };
}
"""


def captura_acostada(pagina, nombre: str) -> None:
    pagina.wait_for_timeout(600)
    pagina.screenshot(path=str(CAPTURAS_TABLET / f"{nombre}.png"), full_page=True)
    print("  captura: tablet/" + nombre)
    revisar(pagina, nombre)


def comprobar_acostada(pagina, donde: str, ficha_minima: float) -> dict:
    pagina.wait_for_timeout(250)
    m = pagina.evaluate(MEDIDAS_ACOSTADA)
    print(f"  {donde}: fichas de {m['ficha']:.0f} x {m['fichaAlto']:.0f} px, espacios de la bandeja de {m['hueco']:.0f} px")
    comprobar(m["alLado"], f"[{donde}] la bandeja y los botones van al lado del tapete")
    comprobar(m["zonaAlto"] >= m["alto"] * 0.9, f"[{donde}] el tapete usa todo el alto ({m['zonaAlto']:.0f} de {m['alto']} px)")
    comprobar(m["mesaDentro"] and m["fichasDentro"], f"[{donde}] todas las fichas caben dentro del tapete")
    comprobar(m["todoALaVista"], f"[{donde}] tapete, bandeja y botones se ven sin mover la pantalla")
    comprobar(m["sinRodar"], f"[{donde}] la pantalla no necesita rodar")
    comprobar(m["ficha"] >= ficha_minima, f"[{donde}] fichas de {m['ficha']:.0f} px (mínimo {ficha_minima})")
    return m


def jugar_acostada(pagina, sufijo: str, minimos: dict[int, float], hueco_minimo: float) -> None:
    """El solitario con la pantalla acostada: niveles 1, 20 y 30, y la bandeja llena del 30."""
    # ---------- nivel 1: tocar, deshacer y pista ----------
    pagina.goto(BASE + "#/solitario/1")
    pagina.wait_for_selector(".mesa .ficha")
    n1 = solitario[0]
    m = comprobar_acostada(pagina, f"acostada{sufijo} nivel 1", minimos[1])
    comprobar(m["hueco"] >= hueco_minimo, f"[acostada{sufijo}] espacios de la bandeja de {m['hueco']:.0f} px (mínimo {hueco_minimo})")
    comprobar(pagina.locator(".hueco").count() == n1["bandeja"], f"[acostada{sufijo}] la bandeja del nivel 1 muestra sus {n1['bandeja']} espacios")
    tocar(pagina, f"[data-id='{n1['solucion'][0]}']")
    comprobar(pagina.locator(".ficha-bandeja").count() == 1, f"[acostada{sufijo}] la ficha pasa a la bandeja")
    captura_acostada(pagina, f"acostada{sufijo}-solitario-nivel-01")
    tocar(pagina, "[data-accion=deshacer]")
    comprobar(pagina.locator(".ficha-bandeja").count() == 0, f"[acostada{sufijo}] deshacer devuelve la ficha")
    tocar(pagina, "[data-accion=pista]")
    comprobar(pagina.locator(".ficha.con-pista").count() == 1, f"[acostada{sufijo}] la pista ilumina una ficha")
    comprobar_acostada(pagina, f"acostada{sufijo} nivel 1 con pista", minimos[1])
    captura_acostada(pagina, f"acostada{sufijo}-solitario-nivel-01-pista")

    # ---------- nivel 20 ----------
    pagina.goto(BASE + "#/solitario/20")
    pagina.wait_for_selector(".mesa .ficha")
    n20 = solitario[19]
    comprobar(pagina.locator(".mesa .ficha").count() == len(n20["fichas"]), f"[acostada{sufijo}] nivel 20: están todas las fichas")
    comprobar(pagina.locator(".hueco").count() == n20["bandeja"], f"[acostada{sufijo}] nivel 20: la bandeja muestra sus {n20['bandeja']} espacios")
    comprobar_acostada(pagina, f"acostada{sufijo} nivel 20", minimos[20])
    captura_acostada(pagina, f"acostada{sufijo}-solitario-nivel-20")
    for paso in n20["solucion"][:3]:
        tocar(pagina, f"[data-id='{paso}']")
    pagina.wait_for_timeout(600)
    comprobar_acostada(pagina, f"acostada{sufijo} nivel 20 a medias", minimos[20])
    captura_acostada(pagina, f"acostada{sufijo}-solitario-nivel-20-a-medias")

    # ---------- nivel 30 y bandeja llena ----------
    pagina.goto(BASE + "#/solitario/30")
    pagina.wait_for_selector(".mesa .ficha")
    n30 = solitario[29]
    comprobar(pagina.locator(".mesa .ficha").count() == len(n30["fichas"]), f"[acostada{sufijo}] nivel 30: están todas las fichas")
    comprobar(pagina.locator(".hueco").count() == n30["bandeja"], f"[acostada{sufijo}] nivel 30: la bandeja muestra sus {n30['bandeja']} espacios")
    comprobar_acostada(pagina, f"acostada{sufijo} nivel 30", minimos[30])
    captura_acostada(pagina, f"acostada{sufijo}-solitario-nivel-30")
    pagina.locator(".ficha.tapada").first.dispatch_event("click")
    comprobar("otra encima" in texto_aviso(pagina), f"[acostada{sufijo}] tocar una ficha tapada avisa sin regaño")
    vistos: set[str] = set()
    for _ in range(12):
        if pagina.locator(".trabada:not([hidden])").count():
            break
        for ficha in pagina.locator(".ficha:not(.tapada)").all():
            tipo = ficha.get_attribute("data-tipo")
            if tipo not in vistos:
                vistos.add(tipo)
                ficha.click()
                break
    comprobar(pagina.locator(".trabada:not([hidden])").count() == 1, f"[acostada{sufijo}] con la bandeja llena aparece el aviso amable")
    comprobar(pagina.locator(".ficha-bandeja").count() == n30["bandeja"], f"[acostada{sufijo}] la bandeja llena muestra sus {n30['bandeja']} fichas")
    cabe = pagina.evaluate("""() => {
      const t = document.querySelector('.trabada').getBoundingClientRect(), z = document.querySelector('.zona-mesa').getBoundingClientRect();
      const b = document.querySelector('[data-accion=deshacer-trabada]').getBoundingClientRect();
      return t.top >= z.top && t.bottom <= z.bottom && t.left >= z.left && t.right <= z.right && b.height >= 56 && b.bottom <= window.innerHeight;
    }""")
    comprobar(cabe, f"[acostada{sufijo}] el aviso de bandeja llena y su botón «Deshacer» caben dentro del tapete")
    comprobar_acostada(pagina, f"acostada{sufijo} nivel 30 bandeja llena", minimos[30])
    captura_acostada(pagina, f"acostada{sufijo}-solitario-nivel-30-bandeja-llena")
    tocar(pagina, "[data-accion=deshacer-trabada]")
    comprobar(pagina.locator(".trabada:not([hidden])").count() == 0, f"[acostada{sufijo}] el botón grande «Deshacer» destraba")
    comprobar(pagina.locator(".ficha-bandeja").count() == n30["bandeja"] - 1, f"[acostada{sufijo}] al deshacer queda un espacio libre en la bandeja")
    tocar(pagina, "[data-accion=volver]")
    pagina.wait_for_selector(".tarjeta")
    comprobar(pagina.locator("[data-accion=seguir]").count() == 1, f"[acostada{sufijo}] «Volver» lleva al inicio y guarda la partida")


MEDIDAS_HOJA = """
() => {
  const caja = (s) => { const e = document.querySelector(s); return e ? e.getBoundingClientRect() : null; };
  const hoja = caja('.su-tablero, .so-cuadricula');
  const casillas = [...document.querySelectorAll('.su-casilla, .so-celda')].map((c) => c.getBoundingClientRect());
  const columna = [...document.querySelectorAll('.juego > .barra, .juego > .aviso, .juego > .teclado, .juego > .so-tema, .juego > .so-lista, .juego > .acciones')].map((c) => c.getBoundingClientRect());
  const botones = [...document.querySelectorAll('.juego .boton, .juego .tecla')].map((c) => c.getBoundingClientRect());
  const teclas = [...document.querySelectorAll('.juego .tecla')].map((c) => c.getBoundingClientRect());
  const palabras = [...document.querySelectorAll('.so-palabra')].map((c) => ({ alto: c.getBoundingClientRect().height, renglon: parseFloat(getComputedStyle(c).lineHeight) }));
  const aviso = document.querySelector('.juego > .aviso'), ra = aviso.getBoundingClientRect();
  const alto = window.innerHeight, ancho = window.innerWidth;
  const dentro = (r) => r.top >= -1 && r.left >= -1 && r.bottom <= alto + 1 && r.right <= ancho + 1;
  // que ninguna pieza de la columna pise a otra (el tema y la lista de la sopa van pegados a propósito)
  // (en el celular acostado, los botones de la sopa van al lado de la lista: por eso se mira también el ancho)
  let sinPisarse = true;
  for (let i = 0; i < columna.length; i++) for (let k = i + 1; k < columna.length; k++) {
    const a = columna[i], b = columna[k];
    const vertical = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top), horizontal = Math.min(a.right, b.right) - Math.max(a.left, b.left);
    if (vertical > 13 && horizontal > 1) sinPisarse = false;
  }
  return {
    casilla: Math.min(...casillas.map((r) => r.width)), casillaAlto: Math.min(...casillas.map((r) => r.height)),
    hojaAlto: hoja.height, hojaAncho: hoja.width, alto,
    alLado: columna.every((r) => r.left >= hoja.right - 1),
    casillasDentro: casillas.every((r) => r.top >= hoja.top - 1 && r.bottom <= hoja.bottom + 1 && r.left >= hoja.left - 1 && r.right <= hoja.right + 1),
    todoALaVista: dentro(hoja) && columna.every(dentro) && botones.every(dentro),
    sinPisarse,
    sinRodar: document.documentElement.scrollHeight <= alto + 1 && document.documentElement.scrollWidth <= ancho + 1,
    botonMinimo: Math.min(...botones.map((r) => r.height)),
    teclaMinima: teclas.length ? Math.min(...teclas.map((r) => Math.min(r.width, r.height))) : 99,
    palabrasEnUnRenglon: palabras.every((q) => q.alto <= q.renglon * 1.7 + 8),
    avisoCabe: aviso.scrollHeight <= aviso.clientHeight + 2 && ra.height > 0,
    letra: parseFloat(getComputedStyle(aviso).fontSize),
  };
}
"""


def comprobar_hoja(pagina, donde: str, casilla_minima: float) -> dict:
    pagina.wait_for_timeout(300)
    m = pagina.evaluate(MEDIDAS_HOJA)
    print(f"  {donde}: casillas de {m['casilla']:.0f} px, hoja de {m['hojaAncho']:.0f} x {m['hojaAlto']:.0f} px")
    comprobar(m["alLado"], f"[{donde}] «Volver», el aviso, el teclado o la lista y los botones van al lado de la hoja")
    comprobar(m["hojaAlto"] >= m["alto"] * 0.9, f"[{donde}] la hoja usa todo el alto ({m['hojaAlto']:.0f} de {m['alto']} px)")
    comprobar(abs(m["hojaAlto"] - m["hojaAncho"]) <= 1, f"[{donde}] la hoja es cuadrada")
    comprobar(m["casillasDentro"], f"[{donde}] todas las casillas caben dentro de la hoja")
    comprobar(m["todoALaVista"], f"[{donde}] hoja, columna y botones se ven sin mover la pantalla")
    comprobar(m["sinPisarse"], f"[{donde}] nada de la columna queda encima de otra cosa")
    comprobar(m["sinRodar"], f"[{donde}] la pantalla no necesita rodar")
    comprobar(m["casilla"] >= casilla_minima and abs(m["casilla"] - m["casillaAlto"]) <= 1.5, f"[{donde}] casillas de {m['casilla']:.0f} px (mínimo {casilla_minima})")
    comprobar(m["botonMinimo"] >= 55.5 and m["teclaMinima"] >= 55.5, f"[{donde}] botones y teclas de 56 px o más (el menor: {min(m['botonMinimo'], m['teclaMinima']):.0f})")
    comprobar(m["palabrasEnUnRenglon"], f"[{donde}] cada palabra de la lista va en un solo renglón")
    comprobar(m["avisoCabe"], f"[{donde}] el aviso se lee completo")
    comprobar(m["letra"] >= 19.9, f"[{donde}] la letra del aviso mide {m['letra']:.0f} px (mínimo 20)")
    return m


def jugar_hojas_acostadas(pagina, sufijo: str, minimos: dict[str, float], muy_grande: bool = False) -> None:
    """El sudoku y la sopa con la pantalla acostada: la hoja a todo lo alto y lo demás en una columna al lado."""
    pagina.goto(BASE)
    pagina.wait_for_selector(".tarjeta")
    if muy_grande:
        pagina.goto(BASE + "#/ajustes")
        tocar(pagina, "[data-letra=muy-grande]")
        comprobar(pagina.evaluate("document.documentElement.dataset.letra") == "muy-grande", f"[acostada{sufijo}] queda puesta la letra «Muy grande»")
    cual = f"acostada{sufijo}"

    # ---------- Sudoku fácil 1: se juega entero ----------
    pagina.goto(BASE + "#/sudoku/facil/1")
    pagina.wait_for_selector(".su-tablero")
    nivel = sudoku["facil"][0]
    tablero, solucion = nivel["tablero"], nivel["solucion"]
    vacias = [i for i, v in enumerate(tablero) if v == "0"]
    comprobar_hoja(pagina, f"{cual} sudoku", minimos["sudoku"])
    comprobar(pagina.locator(".teclado .tecla").count() == 10, f"[{cual}] el teclado tiene los 9 números y «Borrar»")
    captura_acostada(pagina, f"acostada-sudoku{sufijo}-inicio")

    # un número repetido: el aviso más largo; después deshacer
    primera = vacias[0]
    fila = primera // 9
    repetido = next(v for v in tablero[fila * 9:fila * 9 + 9] if v != "0")
    tocar(pagina, f"[data-casilla='{primera}']")
    tocar(pagina, f"[data-num='{repetido}']")
    comprobar(pagina.locator(".su-casilla.choca").count() >= 2, f"[{cual}] sudoku: el número repetido se marca")
    comprobar("Ya hay otro" in texto_aviso(pagina), f"[{cual}] sudoku: avisa del número repetido")
    comprobar_hoja(pagina, f"{cual} sudoku con aviso largo", minimos["sudoku"])
    tocar(pagina, "[data-accion=deshacer]")
    comprobar(pagina.locator(f"[data-casilla='{primera}'] .su-num").count() == 0, f"[{cual}] sudoku: deshacer quita el número")
    # borrar
    tocar(pagina, f"[data-num='{solucion[primera]}']")
    tocar(pagina, "[data-accion=borrar]")
    comprobar(pagina.locator(f"[data-casilla='{primera}'] .su-num").count() == 0, f"[{cual}] sudoku: «Borrar» quita el número")
    # lápiz
    tocar(pagina, "[data-accion=lapiz]")
    for n in ("2", "7", "9"):
        tocar(pagina, f"[data-num='{n}']")
    comprobar(pagina.locator(f"[data-casilla='{primera}'] .su-notas").count() == 1, f"[{cual}] sudoku: el lápiz anota en pequeño")
    comprobar_hoja(pagina, f"{cual} sudoku con lápiz", minimos["sudoku"])
    tocar(pagina, "[data-accion=lapiz]")
    # medio tablero, y pista
    for i in vacias[1: len(vacias) // 2]:
        tocar(pagina, f"[data-casilla='{i}']")
        tocar(pagina, f"[data-num='{solucion[i]}']")
    tocar(pagina, f"[data-casilla='{vacias[len(vacias) // 2]}']")
    captura_acostada(pagina, f"acostada-sudoku{sufijo}-a-medias")
    tocar(pagina, "[data-accion=pista]")
    comprobar(pagina.locator(".su-casilla.con-pista").count() == 1, f"[{cual}] sudoku: la pista ilumina una casilla")
    comprobar(len(texto_aviso(pagina)) > 10, f"[{cual}] sudoku: la pista trae su texto")
    comprobar_hoja(pagina, f"{cual} sudoku con pista", minimos["sudoku"])
    captura_acostada(pagina, f"acostada-sudoku{sufijo}-pista")
    # se termina
    for i in vacias:
        numero = pagina.locator(f"[data-casilla='{i}'] .su-num")
        if numero.count() and numero.inner_text() == solucion[i]:
            continue
        tocar(pagina, f"[data-casilla='{i}']")
        tocar(pagina, f"[data-num='{solucion[i]}']")
    pagina.wait_for_selector(".fin-mensaje")
    comprobar(len(pagina.locator(".fin-mensaje").inner_text()) > 3, f"[{cual}] sudoku: se puede terminar y aparece el mensaje de fin")

    # ---------- Sopa: fácil (8 × 8) y difícil (10 × 10, la lista más larga) ----------
    celda = lambda c: f"[data-celda='{c[0]},{c[1]}']"
    for dificultad in ("facil", "dificil"):
        pagina.goto(BASE + f"#/sopa/{dificultad}/1")
        pagina.wait_for_selector(".so-cuadricula")
        nivel_sopa = sopa[dificultad][0]
        palabras = nivel_sopa["palabras"]
        donde = f"{cual} sopa {dificultad}"
        comprobar(pagina.locator(".so-celda").count() == nivel_sopa["lado"] ** 2, f"[{donde}] están todas las letras")
        comprobar(pagina.locator(".so-palabra").count() == len(palabras), f"[{donde}] la lista trae sus {len(palabras)} palabras")
        comprobar_hoja(pagina, donde, minimos[f"sopa-{dificultad}"])
        # un intento que no es palabra, un acierto, deshacer y pista
        tocar(pagina, celda(palabras[0]["celdas"][0]))
        comprobar(pagina.locator(".so-celda.primera").count() == 1, f"[{donde}] la primera letra queda marcada")
        tocar(pagina, celda(palabras[0]["celdas"][1]))
        comprobar("Prueba otra vez" in texto_aviso(pagina), f"[{donde}] el intento fallido avisa con calma")
        tocar(pagina, celda(palabras[0]["celdas"][0]))
        tocar(pagina, celda(palabras[0]["celdas"][-1]))
        comprobar(pagina.locator(".so-palabra.hallada").count() == 1 and pagina.locator(".so-trazos line").count() == 1, f"[{donde}] la palabra queda resaltada y tachada")
        tocar(pagina, "[data-accion=deshacer]")
        comprobar(pagina.locator(".so-palabra.hallada").count() == 0, f"[{donde}] deshacer devuelve la palabra a la lista")
        tocar(pagina, "[data-accion=pista]")
        comprobar(pagina.locator(".so-celda.con-pista").count() == 1 and pagina.locator(".so-palabra.con-pista").count() == 1, f"[{donde}] la pista ilumina una letra y su palabra")
        comprobar_hoja(pagina, f"{donde} con pista", minimos[f"sopa-{dificultad}"])
        captura_acostada(pagina, f"acostada-sopa{sufijo}-{dificultad}-pista")
        # todas menos una: la lista con casi todo tachado es la que más espacio pide
        for palabra in palabras[:-1]:
            tocar(pagina, celda(palabra["celdas"][0]))
            tocar(pagina, celda(palabra["celdas"][-1]))
        comprobar(pagina.locator(".so-palabra.hallada").count() == len(palabras) - 1, f"[{donde}] se encuentran las palabras tocando primera y última letra")
        tocar(pagina, celda(palabras[-1]["celdas"][0]))
        comprobar_hoja(pagina, f"{donde} casi lista", minimos[f"sopa-{dificultad}"])
        captura_acostada(pagina, f"acostada-sopa{sufijo}-{dificultad}-a-medias")
        tocar(pagina, celda(palabras[-1]["celdas"][-1]))
        pagina.wait_for_selector(".fin-mensaje")
        comprobar(len(pagina.locator(".fin-mensaje").inner_text()) > 3, f"[{donde}] se puede terminar y aparece el mensaje de fin")

    # «Volver» desde la columna
    pagina.goto(BASE + "#/sopa/medio/1")
    pagina.wait_for_selector(".so-cuadricula")
    comprobar_hoja(pagina, f"{cual} sopa medio", minimos["sopa-medio"])
    tocar(pagina, "[data-accion=volver]")
    pagina.wait_for_selector(".tarjeta")
    comprobar(True, f"[{cual}] «Volver» lleva al inicio")


# ---------- Niveles sin fin ----------

FRASES_PROHIBIDAS = ("terminaste los", "todos los niveles", " de 30", " de 20", "se acab", "compra", "paga", "último nivel")


def sin_frases_de_final(pagina, donde: str) -> None:
    """Nada en la pantalla suena a que se acabó o a que hay que pagar."""
    texto = pagina.locator("#pantalla").inner_text().lower()
    malas = [f for f in FRASES_PROHIBIDAS if f in texto]
    comprobar(not malas, f"[{donde}] nada suena a que se acabó o a pagar {malas}")


def poner_avance(pagina, hasta: dict[str, int], muy_grande: bool) -> None:
    """Deja puesto a mano el avance: niveles terminados del 1 al que se diga, sin partidas a medias."""
    hechos = {clave: {str(n): {"segundos": 200, "pistas": 0, "fecha": "2026-11-10"} for n in range(1, tope + 1)} for clave, tope in hasta.items()}
    guardado = {
        "version": 1, "hechos": hechos, "tiempos": {}, "dias": [], "sellos": {}, "enCurso": {},
        "ajustes": {"letra": "muy-grande" if muy_grande else "grande", "sonido": False},
    }
    pagina.goto(BASE)
    pagina.wait_for_selector(".tarjeta")
    pagina.evaluate("d => localStorage.setItem('matatiempo.v1', d)", json.dumps(guardado))
    pagina.reload()
    pagina.wait_for_selector(".tarjeta")


def nivel_nuevo(pagina, juego: str, dificultad: str, n: int) -> dict:
    """El nivel n como lo crea el motor en el aparato (para saber su solución)."""
    return pagina.evaluate(
        """([juego, dificultad, n]) => import('./js/logica/niveles.js').then((m) =>
            juego === 'sudoku' ? m.crearSudoku(dificultad, n) : juego === 'sopa' ? m.crearSopa(dificultad, n) : m.crearSolitario(n))""",
        [juego, dificultad, n])


def jugar_sin_fin(pagina, sufijo: str, muy_grande: bool = False, acostada: dict | None = None) -> None:
    """Los niveles que crea el motor: se juegan, se retoman a medias y la pantalla final ofrece el siguiente.
    acostada: los mínimos de casilla y ficha si la pantalla está acostada (None si está parada)."""
    cual = f"sin fin{sufijo}"

    def foto(nombre: str) -> None:
        if acostada:
            captura_acostada(pagina, f"acostada-sinfin{sufijo}-{nombre}")
        else:
            captura(pagina, f"30-sinfin-{nombre}{sufijo}")

    def salir_y_seguir(juego: str, texto: str, espera: str) -> None:
        # salir al inicio y cerrar y abrir la app: la partida a medias del nivel nuevo sigue ahí
        pagina.goto(BASE)
        pagina.wait_for_selector(".tarjeta")
        pagina.reload()
        pagina.wait_for_selector(".tarjeta")
        comprobar(pagina.evaluate("j => (JSON.parse(localStorage.getItem('matatiempo.v1')).enCurso[j] || {}).nivel", juego) is not None, f"[{cual}] {juego}: la partida a medias queda guardada")
        comprobar(texto in pagina.locator("[data-accion=seguir]").inner_text(), f"[{cual}] «Seguir donde iba» nombra {texto}")
        tocar(pagina, "[data-accion=seguir]")
        pagina.wait_for_selector(espera)

    def fin_ofrece(juego: str, n: int, espera: str) -> None:
        pagina.wait_for_selector(".fin-mensaje")
        boton_sig = pagina.locator("[data-accion=siguiente]")
        comprobar(boton_sig.count() == 1 and boton_sig.get_attribute("data-nivel") == str(n), f"[{cual}] {juego}: la pantalla final ofrece el nivel {n}")
        comprobar(f"nivel {n}" in boton_sig.inner_text(), f"[{cual}] {juego}: el botón grande dice «Siguiente: nivel {n}»")
        comprobar(pagina.locator(".fin-todos").count() == 0, f"[{cual}] {juego}: no aparece «terminaste todos»")
        sin_frases_de_final(pagina, f"{cual} fin {juego}")
        foto(f"fin-{juego}")
        tocar(pagina, "[data-accion=siguiente]")
        pagina.wait_for_selector(espera)
        comprobar(pagina.locator(".barra-titulo p").inner_text().strip() == f"Nivel {n}", f"[{cual}] {juego}: «Siguiente» abre el nivel {n}")

    poner_avance(pagina, {"sudoku/facil": 30, "solitario/todos": 30, "sopa/facil": 20}, muy_grande)

    # ---------- Sudoku fácil 31 ----------
    tocar(pagina, "[data-juego=sudoku]")
    pagina.wait_for_selector("[data-dificultad=facil]")
    comprobar("Vas en el nivel 31" in pagina.locator("[data-dificultad=facil]").inner_text(), f"[{cual}] sudoku: con los 30 hechos, el botón grande lleva al 31")
    sin_frases_de_final(pagina, f"{cual} sudoku dificultad")
    foto("sudoku-dificultad")
    tocar(pagina, "[data-dificultad=facil]")
    pagina.wait_for_selector(".su-tablero")
    comprobar(pagina.locator(".barra-titulo p").inner_text().strip() == "Nivel 31", f"[{cual}] sudoku: el subtítulo dice «Nivel 31», sin «de»")
    s31 = nivel_nuevo(pagina, "sudoku", "facil", 31)
    tablero, solucion = s31["tablero"], s31["solucion"]
    vacias = [i for i, v in enumerate(tablero) if v == "0"]
    comprobar(pagina.locator(".su-casilla.fija").count() == 81 - len(vacias), f"[{cual}] sudoku 31: el tablero es el que crea el motor")
    if acostada:
        comprobar_hoja(pagina, f"{cual} sudoku 31", acostada["sudoku"])
    mitad = len(vacias) // 2
    for i in vacias[:mitad]:
        tocar(pagina, f"[data-casilla='{i}']")
        tocar(pagina, f"[data-num='{solucion[i]}']")
    foto("sudoku-31-a-medias")
    salir_y_seguir("sudoku", "nivel 31", ".su-tablero")
    comprobar(pagina.locator(".barra-titulo p").inner_text().strip() == "Nivel 31", f"[{cual}] sudoku: se retoma el nivel 31")
    comprobar(pagina.locator(f"[data-casilla='{vacias[0]}'] .su-num").inner_text() == solucion[vacias[0]]
              and pagina.locator(f"[data-casilla='{vacias[mitad - 1]}'] .su-num").inner_text() == solucion[vacias[mitad - 1]]
              and pagina.locator(".su-casilla.fija").count() == 81 - len(vacias), f"[{cual}] sudoku 31: vuelve el mismo tablero, con lo que iba puesto")
    for i in vacias[mitad:]:
        tocar(pagina, f"[data-casilla='{i}']")
        tocar(pagina, f"[data-num='{solucion[i]}']")
    fin_ofrece("sudoku", 32, ".su-tablero")

    # ---------- Solitario 31 ----------
    pagina.goto(BASE + "#/solitario")
    pagina.wait_for_selector("[data-accion=jugar]")
    comprobar("Vas en el nivel 31" in pagina.locator("[data-accion=jugar]").inner_text(), f"[{cual}] solitario: con los 30 hechos, «Jugar» lleva al 31")
    sin_frases_de_final(pagina, f"{cual} solitario entrada")
    tocar(pagina, "[data-accion=jugar]")
    pagina.wait_for_selector(".mesa .ficha")
    comprobar(pagina.locator(".barra-titulo p").inner_text().strip() == "Nivel 31", f"[{cual}] solitario: el subtítulo dice «Nivel 31», sin «de»")
    f31 = nivel_nuevo(pagina, "solitario", "todos", 31)
    pasos, total = f31["solucion"], len(f31["fichas"])
    comprobar(pagina.locator(".mesa .ficha").count() == total, f"[{cual}] solitario 31: están todas las fichas")
    comprobar(pagina.locator(".hueco").count() == f31["bandeja"], f"[{cual}] solitario 31: la bandeja muestra sus espacios")
    if acostada and acostada["ficha"]:
        comprobar_acostada(pagina, f"{cual} solitario 31", acostada["ficha"])
    for paso in pasos[:5]:
        tocar(pagina, f"[data-id='{paso}']")
    pagina.wait_for_timeout(600)
    en_mesa = pagina.locator(".mesa .ficha").count()
    foto("solitario-31-a-medias")
    salir_y_seguir("solitario", "nivel 31", ".mesa .ficha")
    comprobar(pagina.locator(".mesa .ficha").count() == en_mesa == total - 5, f"[{cual}] solitario 31: se retoma con las mismas fichas en la mesa")
    for paso in pasos[5:]:
        tocar(pagina, f"[data-id='{paso}']")
    fin_ofrece("solitario", 32, ".mesa .ficha")

    # ---------- Sopa fácil 21 ----------
    pagina.goto(BASE + "#/sopa")
    pagina.wait_for_selector("[data-dificultad=facil]")
    comprobar("Vas en el nivel 21" in pagina.locator("[data-dificultad=facil]").inner_text(), f"[{cual}] sopa: con las 20 hechas, el botón grande lleva a la 21")
    sin_frases_de_final(pagina, f"{cual} sopa dificultad")
    tocar(pagina, "[data-dificultad=facil]")
    pagina.wait_for_selector(".so-cuadricula")
    comprobar(pagina.locator(".barra-titulo p").inner_text().strip() == "Nivel 21", f"[{cual}] sopa: el subtítulo dice «Nivel 21», sin «de»")
    p21 = nivel_nuevo(pagina, "sopa", "facil", 21)
    palabras = p21["palabras"]
    celda = lambda c: f"[data-celda='{c[0]},{c[1]}']"
    comprobar(pagina.locator(".so-celda").count() == p21["lado"] ** 2 and pagina.locator(".so-palabra").count() == len(palabras), f"[{cual}] sopa 21: están las letras y la lista de palabras")
    if acostada:
        comprobar_hoja(pagina, f"{cual} sopa 21", acostada["sopa-facil"])
    for palabra in palabras[:2]:
        tocar(pagina, celda(palabra["celdas"][0]))
        tocar(pagina, celda(palabra["celdas"][-1]))
    comprobar(pagina.locator(".so-palabra.hallada").count() == 2, f"[{cual}] sopa 21: se encuentran palabras")
    foto("sopa-21-a-medias")
    salir_y_seguir("sopa", "nivel 21", ".so-cuadricula")
    comprobar(pagina.locator(".so-palabra.hallada").count() == 2 and pagina.locator(".so-trazos line").count() == 2, f"[{cual}] sopa 21: se retoma con sus palabras halladas")
    for palabra in palabras[2:]:
        tocar(pagina, celda(palabra["celdas"][0]))
        tocar(pagina, celda(palabra["celdas"][-1]))
    fin_ofrece("sopa", 22, ".so-cuadricula")

    # ---------- La lista de niveles, yendo en el 80 y en el 300 ----------
    def rotulo() -> str:
        return pagina.locator(".hoja-rotulo").inner_text().strip()

    def hoja_bien(donde: str, primero: int) -> None:
        pagina.wait_for_timeout(320)
        numeros = [int(x) for x in pagina.locator(".niveles .nivel").evaluate_all("els => els.map((e) => e.dataset.nivel)")]
        comprobar(rotulo() == f"Niveles {primero} a {primero + 19}", f"[{donde}] el rótulo dice «Niveles {primero} a {primero + 19}» (dice «{rotulo()}»)")
        comprobar(numeros == list(range(primero, primero + 20)), f"[{donde}] la hoja trae 20 niveles, del {primero} al {primero + 19}: no es una lista eterna")
        medidas = pagina.evaluate("""() => {
          const n = [...document.querySelectorAll('.niveles .nivel')].map((e) => { const r = e.getBoundingClientRect(), t = e.querySelector('.nivel-num').getBoundingClientRect(); return { alto: r.height, cabe: t.left >= r.left + 2 && t.right <= r.right - 2 }; });
          return { alto: Math.min(...n.map((x) => x.alto)), caben: n.every((x) => x.cabe) };
        }""")
        comprobar(medidas["alto"] >= 55.5 and medidas["caben"], f"[{donde}] cada nivel mide 56 px o más y su número cabe entero")
        sin_frases_de_final(pagina, donde)

    for tope in (80, 300):
        poner_avance(pagina, {"sudoku/facil": tope, "solitario/todos": tope, "sopa/facil": tope}, muy_grande)
        donde = f"{cual} lista {tope}"
        pagina.goto(BASE + "#/sudoku")
        pagina.wait_for_selector("[data-dificultad=facil]")
        comprobar(f"Vas en el nivel {tope + 1}" in pagina.locator("[data-dificultad=facil]").inner_text(), f"[{donde}] el botón grande lleva al {tope + 1}")
        tocar(pagina, "[data-niveles=facil]")
        pagina.wait_for_selector(".niveles")
        hoja_bien(donde, tope + 1)
        comprobar(pagina.locator(".nivel.sigue").get_attribute("data-nivel") == str(tope + 1), f"[{donde}] la lista abre donde va: el {tope + 1} está resaltado")
        comprobar(pagina.locator(".nivel.hecho").count() == 0, f"[{donde}] en la hoja que sigue no hay niveles terminados")
        comprobar(pagina.locator("[data-accion=hoja-donde-voy]").is_hidden(), f"[{donde}] en su hoja no aparece «Ir a donde voy»")
        comprobar(pagina.locator("[data-accion=hoja-principio]").is_visible(), f"[{donde}] «Ir al nivel 1» está a la vista")
        foto(f"lista-{tope}")
        # los anteriores se pueden repetir
        tocar(pagina, "[data-accion=hoja-anterior]")
        hoja_bien(f"{donde} anteriores", tope - 19)
        comprobar(pagina.locator(".nivel.hecho").count() == 20, f"[{donde}] la hoja anterior muestra sus 20 niveles terminados")
        comprobar(pagina.locator("[data-accion=hoja-donde-voy]").is_visible() and f"nivel {tope + 1}" in pagina.locator("[data-accion=hoja-donde-voy]").inner_text(), f"[{donde}] fuera de su hoja aparece «Ir a donde voy: nivel {tope + 1}»")
        foto(f"lista-{tope}-anteriores")
        # hasta el principio, de un toque
        tocar(pagina, "[data-accion=hoja-principio]")
        hoja_bien(f"{donde} principio", 1)
        comprobar(not pagina.locator("[data-accion=hoja-anterior]").is_visible(), f"[{donde}] en la primera hoja no hay «Anteriores»")
        comprobar(pagina.locator("[data-accion=hoja-siguiente]").is_visible(), f"[{donde}] «Siguientes» sigue a la vista")
        foto(f"lista-{tope}-principio")
        tocar(pagina, "[data-accion=hoja-siguiente]")
        hoja_bien(f"{donde} segunda hoja", 21)
        tocar(pagina, "[data-accion=hoja-donde-voy]")
        hoja_bien(f"{donde} de vuelta", tope + 1)
        # siempre hay más: la hoja siguiente existe y sus niveles se pueden jugar
        tocar(pagina, "[data-accion=hoja-siguiente]")
        hoja_bien(f"{donde} más adelante", tope + 21)
        tocar(pagina, "[data-accion=hoja-anterior]")
        tocar(pagina, "[data-accion=hoja-anterior]")
        tocar(pagina, f"[data-nivel='{tope}']")
        pagina.wait_for_selector(".su-tablero")
        comprobar(pagina.locator(".barra-titulo p").inner_text().strip() == f"Nivel {tope}", f"[{donde}] un nivel ya terminado se abre para repetirlo")
        # el solitario: su entrada trae la misma lista
        pagina.goto(BASE + "#/solitario")
        pagina.wait_for_selector(".niveles")
        comprobar(f"Vas en el nivel {tope + 1}" in pagina.locator("[data-accion=jugar]").inner_text(), f"[{donde}] solitario: «Jugar» lleva al {tope + 1}")
        hoja_bien(f"{donde} solitario", tope + 1)
        foto(f"lista-{tope}-solitario")
        tocar(pagina, "[data-accion=jugar]")
        pagina.wait_for_selector(".mesa .ficha")
        comprobar(pagina.locator(".barra-titulo p").inner_text().strip() == f"Nivel {tope + 1}", f"[{donde}] solitario: abre el nivel {tope + 1}")
        if acostada and acostada["ficha"]:
            comprobar_acostada(pagina, f"{donde} solitario {tope + 1}", acostada["ficha"])
        # y la sopa, en un nivel bien adelante
        pagina.goto(BASE + f"#/sopa/dificil/{tope + 1}")
        pagina.wait_for_selector(".so-cuadricula")
        comprobar(pagina.locator(".barra-titulo p").inner_text().strip() == f"Nivel {tope + 1}" and pagina.locator(".so-palabra").count() == 10, f"[{donde}] sopa difícil {tope + 1}: abre con sus 10 palabras")
        if acostada:
            comprobar_hoja(pagina, f"{donde} sopa difícil {tope + 1}", acostada["sopa-dificil"])
        foto(f"sopa-dificil-{tope + 1}")

    # una partida a medias en un nivel nuevo se ve en la lista y en el botón grande
    pagina.goto(BASE + "#/sudoku/facil/301")
    pagina.wait_for_selector(".su-tablero")
    s301 = nivel_nuevo(pagina, "sudoku", "facil", 301)
    vacia = s301["tablero"].index("0")
    tocar(pagina, f"[data-casilla='{vacia}']")
    tocar(pagina, f"[data-num='{s301['solucion'][vacia]}']")
    pagina.goto(BASE + "#/sudoku")
    pagina.wait_for_selector("[data-dificultad=facil]")
    comprobar("Sigue el nivel 301" in pagina.locator("[data-dificultad=facil]").inner_text(), f"[{cual}] el botón grande avisa de la partida a medias del 301")
    tocar(pagina, "[data-niveles=facil]")
    pagina.wait_for_selector(".niveles")
    comprobar(pagina.locator(".nivel.a-medias").get_attribute("data-nivel") == "301", f"[{cual}] la lista marca el 301 a medias")
    tocar(pagina, "[data-nivel='301']")
    pagina.wait_for_selector(".su-tablero")
    comprobar(pagina.locator(f"[data-casilla='{vacia}'] .su-num").inner_text() == s301["solucion"][vacia], f"[{cual}] el 301 se retoma desde la lista")


# ---------- Android con franjas: el reloj arriba y la barra de gestos abajo ----------

FRANJAS_ANDROID = {"top": 24, "bottom": 24, "left": 0, "right": 0}
SIN_FRANJAS = {"top": 0, "bottom": 0, "left": 0, "right": 0}

MEDIDAS_FRANJAS = """
(f) => {
  const alto = window.innerHeight, ancho = window.innerWidth;
  const sonda = document.createElement('div');
  sonda.style.cssText = 'position:fixed;visibility:hidden;top:env(safe-area-inset-top,0px);bottom:env(safe-area-inset-bottom,0px);left:0;right:0';
  document.body.appendChild(sonda);
  const s = sonda.getBoundingClientRect(); sonda.remove();
  const fuera = [];
  let botonBajo = 999;
  for (const el of document.querySelectorAll('.juego button, .juego .hueco, .juego .so-palabra, .juego .aviso, .juego h1, .juego .barra-titulo p, .juego .bandeja-cuenta')) {
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    const quien = (el.getAttribute('data-accion') || el.className || el.tagName) + ' «' + (el.textContent || '').trim().slice(0, 24) + '»';
    if (r.top < f.top - 1 || r.bottom > alto - f.bottom + 1 || r.left < f.left - 1 || r.right > ancho - f.right + 1) fuera.push(quien + ' (' + Math.round(r.top) + ' a ' + Math.round(r.bottom) + ')');
    if (el.tagName === 'BUTTON' && !el.matches('.su-casilla, .so-celda, .ficha')) botonBajo = Math.min(botonBajo, r.height);
  }
  return {
    arriba: Math.round(s.top), abajo: Math.round(alto - s.bottom),
    sobra: document.documentElement.scrollHeight - alto, fuera: [...new Set(fuera)], botonBajo,
  };
}
"""

AVISO_LARGO_SUDOKU = "El tablero está lleno, pero algún número no cuadra. Toca «Pista» y te muestro cuál."
AVISO_MAS_LARGO = "Por este camino ya no se puede terminar. Toca «Deshacer» un par de veces y prueba otra ficha."


def jugar_con_franjas(contexto, pagina, sufijo: str, franjas: dict, muy_grande: bool, acostado: bool) -> None:
    """Los tres juegos como se ven dentro de la app de Android: nada rueda y nada queda bajo el reloj ni bajo la barra de gestos."""
    if any(franjas.values()):
        contexto.new_cdp_session(pagina).send("Emulation.setSafeAreaInsetsOverride", {"insets": franjas})
    poner_avance(pagina, {}, muy_grande)
    cual = f"franjas{sufijo}"

    def medir(donde: str, foto: str | None = None) -> None:
        pagina.wait_for_timeout(450)
        m = pagina.evaluate(MEDIDAS_FRANJAS, franjas)
        comprobar(m["arriba"] == franjas["top"] and m["abajo"] == franjas["bottom"], f"[{cual}] {donde}: las franjas están puestas ({m['arriba']} y {m['abajo']} px)")
        comprobar(m["sobra"] <= 0, f"[{cual}] {donde}: la pantalla no rueda (sobran {m['sobra']} px)")
        comprobar(not m["fuera"], f"[{cual}] {donde}: todo queda dentro de la pantalla y fuera de las franjas: {m['fuera'][:4]}")
        comprobar(m["botonBajo"] >= 55.5, f"[{cual}] {donde}: ningún botón baja de 56 px ({m['botonBajo']:.0f})")
        revisar(pagina, f"{cual} {donde}")
        if foto:
            carpeta, nombre = (CAPTURAS_TABLET, f"acostada-franjas{sufijo}-{foto}") if acostado else (CAPTURAS, f"40-franjas{sufijo}-{foto}")
            pagina.screenshot(path=str(carpeta / f"{nombre}.png"))
            print("  captura:", ("tablet/" if acostado else "") + nombre)

    pagina.goto(BASE + "#/sudoku/facil/31")
    pagina.wait_for_selector(".su-tablero")
    medir("sudoku fácil 31", "sudoku")
    tocar(pagina, "[data-accion=pista]")
    medir("sudoku fácil 31 con pista")
    pagina.evaluate("t => { document.querySelector('.aviso').textContent = t; }", AVISO_LARGO_SUDOKU)
    medir("sudoku fácil 31 con el aviso más largo", "sudoku-aviso-largo")

    for dificultad, numero in (("facil", 21), ("medio", 1), ("dificil", 1), ("dificil", 21)):
        pagina.goto(BASE + f"#/sopa/{dificultad}/{numero}")
        pagina.wait_for_selector(".so-cuadricula")
        medir(f"sopa {dificultad} {numero}", f"sopa-{dificultad}-{numero}")
        tocar(pagina, "[data-accion=pista]")
        medir(f"sopa {dificultad} {numero} con pista")

    for numero in (1, 20, 30):
        pagina.goto(BASE + f"#/solitario/{numero}")
        pagina.wait_for_selector(".mesa .ficha")
        medir(f"solitario {numero}", f"solitario-{numero:02d}")
        tocar(pagina, "[data-accion=pista]")
        medir(f"solitario {numero} con pista")
    # el aviso más largo que puede dar el solitario (cuando la pista manda a deshacer)
    pagina.evaluate("t => { document.querySelector('.aviso').textContent = t; }", AVISO_MAS_LARGO)
    medir("solitario 30 con el aviso más largo", "solitario-30-aviso-largo")
    if acostado:
        m = pagina.evaluate(MEDIDAS_ACOSTADA)
        print(f"  {cual} solitario 30: fichas de {m['ficha']:.0f} px, espacios de la bandeja de {m['hueco']:.0f} px")
        comprobar(m["alLado"], f"[{cual}] la bandeja y los botones van al lado del tapete")
        comprobar(m["mesaDentro"] and m["fichasDentro"], f"[{cual}] todas las fichas caben dentro del tapete")
        comprobar(m["ficha"] >= 38, f"[{cual}] fichas de {m['ficha']:.0f} px (mínimo 38)")
        comprobar(m["hueco"] >= 44, f"[{cual}] espacios de la bandeja de {m['hueco']:.0f} px (mínimo 44)")


def main() -> None:
    CAPTURAS.mkdir(parents=True, exist_ok=True)
    for vieja in CAPTURAS.glob("*.png"):
        vieja.unlink()
    errores: list[str] = []
    ajenos: list[str] = []

    with sync_playwright() as p:
        navegador = p.chromium.launch()

        def contexto_nuevo(**cambios):
            opciones = {**p.devices["Pixel 7"], "locale": "es-CO", **cambios}
            contexto = navegador.new_context(**opciones)
            pagina = contexto.new_page()
            pagina.on("console", lambda m: errores.append(f"consola: {m.text}") if m.type == "error" else None)
            pagina.on("pageerror", lambda e: errores.append(f"error: {e}"))
            pagina.on("request", lambda r: ajenos.append(r.url) if not r.url.startswith((BASE, "data:", "blob:")) else None)
            contexto.on("request", lambda r: ajenos.append(r.url) if not r.url.startswith((BASE, "data:", "blob:")) else None)
            return contexto, pagina

        # 1. Pixel 7, letra «Grande»: el recorrido completo
        print("Pixel 7, letra Grande")
        contexto, pagina = contexto_nuevo()
        jugar(pagina)

        # cambiar a «Muy grande» y ver que cambia toda la app
        tocar(pagina, "[data-letra=muy-grande]")
        comprobar(pagina.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)") >= 24, "«Muy grande» sube la letra a 24 px")
        comprobar(pagina.evaluate("JSON.parse(localStorage.getItem('matatiempo.v1')).ajustes.letra") == "muy-grande", "el tamaño de letra queda guardado")
        pagina.go_back()
        pagina.wait_for_selector(".tarjeta")
        captura(pagina, "22-inicio-muy-grande")

        # las fichas, todas juntas, para revisar los dibujos
        pagina.goto(BASE + "#/muestra")
        pagina.wait_for_selector(".muestra")
        comprobar(pagina.locator(".muestra-una").count() == 24, "están dibujadas las 24 fichas")
        captura(pagina, "23-las-24-fichas", revisar_tambien=False)

        # sin internet: la app abre igual
        pagina.goto(BASE)
        pagina.wait_for_selector(".tarjeta")
        pagina.evaluate("navigator.serviceWorker.ready.then(() => true)")
        pagina.wait_for_timeout(1500)
        en_cache = pagina.evaluate("caches.open('matatiempo-v6').then(c => c.keys()).then(k => k.length)")
        comprobar(en_cache >= 26, f"quedan guardados todos los archivos para abrir sin internet ({en_cache})")
        contexto.set_offline(True)
        pagina.reload()
        pagina.wait_for_selector(".tarjeta")
        tocar(pagina, "[data-juego=sopa]")
        tocar(pagina, "[data-dificultad=medio]")
        pagina.wait_for_selector(".so-cuadricula")
        comprobar(pagina.locator(".so-celda").count() == 81, "sin internet abre y carga los niveles")
        captura(pagina, "24-sin-internet-sopa-media-muy-grande")
        contexto.set_offline(False)

        # empezar de cero
        pagina.goto(BASE + "#/ajustes")
        tocar(pagina, "[data-accion=empezar-de-cero]")
        tocar(pagina, "[data-accion=si-borrar]")
        comprobar(pagina.evaluate("Object.keys(JSON.parse(localStorage.getItem('matatiempo.v1')).hechos).length") == 0, "«Empezar de cero» borra el avance")
        contexto.close()

        # 2. Pixel 7, letra «Muy grande»: el mismo recorrido completo
        print("Pixel 7, letra Muy grande")
        contexto, pagina = contexto_nuevo()
        jugar(pagina, "-muy-grande", "muy-grande")
        contexto.close()

        # 3. Celular angosto (360 × 640), el caso más apretado
        print("Celular angosto 360 x 640")
        contexto, pagina = contexto_nuevo(viewport={"width": 360, "height": 640})
        jugar(pagina, "-angosto")
        contexto.close()

        # 4. Tableta vertical
        print("Tableta 800 x 1280")
        contexto, pagina = contexto_nuevo(viewport={"width": 800, "height": 1280})
        jugar(pagina, "-tableta")
        contexto.close()

        # 5. Solitario con la pantalla acostada: la tableta del papá (Galaxy Tab A9+, 1280 x 800)
        CAPTURAS_TABLET.mkdir(parents=True, exist_ok=True)
        print("Tableta acostada 1280 x 800")
        contexto, pagina = contexto_nuevo(viewport={"width": 1280, "height": 800})
        jugar_acostada(pagina, "-tablet", {1: 150, 20: 95, 30: 95}, 80)
        # con la letra «Muy grande» también cabe todo
        pagina.goto(BASE + "#/ajustes")
        tocar(pagina, "[data-letra=muy-grande]")
        pagina.goto(BASE + "#/solitario/20")
        pagina.wait_for_selector(".mesa .ficha")
        tocar(pagina, "[data-accion=pista]")
        comprobar_acostada(pagina, "acostada-tablet muy grande nivel 20", 95)
        captura_acostada(pagina, "acostada-tablet-solitario-nivel-20-muy-grande")
        contexto.close()

        # 6. Solitario en un celular acostado (915 x 412)
        print("Celular acostado 915 x 412")
        contexto, pagina = contexto_nuevo(viewport={"width": 915, "height": 412})
        jugar_acostada(pagina, "-celular", {1: 72, 20: 44, 30: 44}, 46)
        contexto.close()

        # 7. Sudoku y sopa acostados, en las dos pantallas y con las dos letras
        minimos_tablet = {"sudoku": 80, "sopa-facil": 90, "sopa-medio": 80, "sopa-dificil": 72}
        minimos_celular = {"sudoku": 40, "sopa-facil": 46, "sopa-medio": 41, "sopa-dificil": 37}
        for nombre, sufijo, tamano, minimos in (
            ("Sudoku y sopa, tableta acostada 1280 x 800", "-tablet", {"width": 1280, "height": 800}, minimos_tablet),
            ("Sudoku y sopa, celular acostado 915 x 412", "-celular", {"width": 915, "height": 412}, minimos_celular),
        ):
            for muy_grande in (False, True):
                print(nombre + (", letra Muy grande" if muy_grande else ""))
                contexto, pagina = contexto_nuevo(viewport=tamano)
                jugar_hojas_acostadas(pagina, sufijo + ("-muy-grande" if muy_grande else ""), minimos, muy_grande)
                contexto.close()

        # 8. Niveles sin fin: los que crea el motor y la lista por hojas, parada y acostada, con las dos letras
        for nombre, sufijo, tamano, acostada in (
            ("Niveles sin fin, Pixel 7", "", None, None),
            ("Niveles sin fin, celular angosto 360 x 640", "-angosto", {"width": 360, "height": 640}, None),
            ("Niveles sin fin, tableta acostada 1280 x 800", "-tablet", {"width": 1280, "height": 800}, {**minimos_tablet, "ficha": 95}),
            ("Niveles sin fin, celular acostado 915 x 412", "-celular", {"width": 915, "height": 412}, {**minimos_celular, "ficha": 44}),
        ):
            for muy_grande in (False, True):
                print(nombre + (", letra Muy grande" if muy_grande else ""))
                contexto, pagina = contexto_nuevo(**({"viewport": tamano} if tamano else {}))
                jugar_sin_fin(pagina, sufijo + ("-muy-grande" if muy_grande else ""), muy_grande, acostada)
                contexto.close()

        # 9. Android con franjas (el reloj y la barra de gestos por encima de la página), y el Android viejo sin ellas
        for nombre, sufijo, tamano, franjas in (
            ("Android con franjas, celular parado 411 x 914", "-parado", {"width": 411, "height": 914}, FRANJAS_ANDROID),
            ("Android con franjas, celular acostado 914 x 411", "-acostado", {"width": 914, "height": 411}, FRANJAS_ANDROID),
            ("Android viejo sin franjas, celular acostado 914 x 363", "-viejo-acostado", {"width": 914, "height": 363}, SIN_FRANJAS),
        ):
            for muy_grande in (False, True):
                print(nombre + (", letra Muy grande" if muy_grande else ""))
                contexto, pagina = contexto_nuevo(viewport=tamano)
                jugar_con_franjas(contexto, pagina, sufijo + ("-muy-grande" if muy_grande else ""), franjas, muy_grande, tamano["width"] > tamano["height"])
                contexto.close()

        navegador.close()

    comprobar(not errores, f"sin errores en la consola: {errores[:5]}")
    comprobar(not ajenos, f"sin pedidos a otros servidores: {sorted(set(ajenos))[:5]}")

    print()
    print(f"{hechas - len(fallas)} de {hechas} comprobaciones bien")
    if fallas:
        print("Fallas:")
        for f in dict.fromkeys(fallas):
            print(" -", f)
        sys.exit(1)


if __name__ == "__main__":
    main()

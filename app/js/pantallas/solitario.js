// Pantalla del solitario de fichas: tablero por capas, bandeja siempre a la vista,
// deshacer sin límite, pista y volver a empezar.

import { crearPartida, tocar, estaLibre, pista as pedirPista, sinSalida, quedan, CATALOGO } from '../logica/solitario.js';
import { h, boton, barra, crearReloj, medirZona } from '../util.js';
import { dibujoFicha } from '../fichas.js';
import { sonido } from '../sonido.js';

const NOMBRES = Object.fromEntries(CATALOGO.map((c) => [c.id, c.nombre]));

export async function pantallaSolitario(ctx, nivel) {
  // Hecho o nuevo: los primeros vienen en datos/ y, del siguiente en adelante, los crea el motor. No hay último.
  if (!Number.isSafeInteger(nivel)) return null;
  const dato = await ctx.nivel('solitario', 'todos', nivel);
  if (!dato) return null;

  // La partida se guarda como la lista de fichas tocadas: deshacer es quitar la última y volver a armar.
  let toques = [];
  let anteriores = []; // listas de toques de antes de «Volver a empezar» (también se deshace)
  let pistas = 0, segundosPrevios = 0;

  const guardado = ctx.progreso.enCurso('solitario');
  if (guardado && guardado.nivel === nivel && Array.isArray(guardado.toques)) {
    toques = guardado.toques.slice();
    anteriores = (guardado.anteriores || []).map((l) => l.slice());
    pistas = guardado.pistas || 0;
    segundosPrevios = guardado.segundos || 0;
  }
  const reloj = crearReloj(segundosPrevios);

  const armar = () => {
    let p = crearPartida(dato);
    for (const id of toques) p = tocar(p, id).partida;
    return p;
  };
  let partida = armar();
  let pistaEn = null, mensaje = '', terminado = false, saliendo = null, espera = null;

  const guardar = () => {
    if (terminado) return;
    if (!toques.length && !anteriores.length) return;
    ctx.progreso.guardarEnCurso('solitario', {
      nivel, toques, anteriores, pistas, segundos: Math.round(reloj.segundos()), cuando: Date.now(),
    });
  };

  // ---------- armar la pantalla ----------

  const zMax = Math.max(...dato.fichas.map((f) => f.z));
  const mesa = h('div', { class: 'mesa', style: { '--ancho': dato.ancho, '--alto': dato.alto, '--capas': zMax } });
  const trabada = h('div', { class: 'trabada', hidden: true },
    h('p', { class: 'trabada-titulo' }, 'La bandeja se llenó'),
    h('p', {}, 'No pasa nada. Deshaz la última ficha y prueba con otra.'),
    boton('Deshacer', { icono: 'deshacer', clase: 'principal boton-grande', 'data-accion': 'deshacer-trabada', onclick: deshacer }),
  );
  const zona = medirZona(h('div', { class: 'zona zona-mesa' }, mesa, trabada));
  const aviso = h('p', { class: 'aviso', role: 'status', 'aria-live': 'polite' });
  const cuenta = h('p', { class: 'bandeja-cuenta' });
  const bandeja = h('div', { class: 'bandeja', role: 'group', 'aria-label': 'Bandeja' });

  const btnDeshacer = boton('Deshacer', { icono: 'deshacer', 'data-accion': 'deshacer', onclick: deshacer });
  const btnPista = boton('Pista', { icono: 'pista', 'data-accion': 'pista', onclick: darPista });
  const btnReiniciar = boton('Volver a empezar', { icono: 'reiniciar', 'data-accion': 'reiniciar', onclick: reiniciar });

  const nodo = h('div', { class: 'juego juego-solitario' },
    barra(ctx, { titulo: 'Solitario', sub: `Nivel ${nivel}` }),
    aviso,
    zona,
    h('div', { class: 'bandeja-caja' },
      h('div', { class: 'bandeja-rotulo' }, h('p', { class: 'bandeja-nombre' }, 'Bandeja'), cuenta),
      bandeja),
    h('div', { class: 'acciones acciones-3' }, btnDeshacer, btnPista, btnReiniciar),
  );

  // ---------- pintar ----------

  function pintar() {
    // tablero: de abajo hacia arriba, para que las de encima queden encima
    const orden = partida.fichas.slice().sort((a, b) => a.z - b.z || a.y - b.y || a.x - b.x);
    mesa.replaceChildren(...orden.map((f) => {
      const libre = estaLibre(partida.fichas, f);
      return h('button', {
        type: 'button',
        class: `ficha${libre ? '' : ' tapada'}${f.z > 0 ? ' alta' : ''}${f.id === pistaEn ? ' con-pista' : ''}`,
        'data-id': f.id, 'data-tipo': f.tipo,
        'aria-label': `${NOMBRES[f.tipo]}${libre ? '' : ', tapada'}`,
        style: { '--x': f.x, '--y': f.y, '--z': f.z },
        html: dibujoFicha(f.tipo),
        onclick: () => tocarFicha(f.id),
      });
    }));

    // bandeja: fichas y espacios vacíos marcados
    const enBandeja = saliendo ? saliendo.lista : partida.enBandeja;
    const huecos = [];
    for (let k = 0; k < partida.bandeja; k++) {
      const f = enBandeja[k];
      huecos.push(h('div', { class: 'hueco' },
        f && h('div', {
          class: `ficha-bandeja${saliendo && saliendo.ids.has(f.id) ? ' se-va' : ''}`,
          role: 'img', 'aria-label': NOMBRES[f.tipo], html: dibujoFicha(f.tipo),
        })));
    }
    bandeja.replaceChildren(...huecos);
    bandeja.style.setProperty('--huecos', partida.bandeja);

    const n = quedan(partida);
    cuenta.textContent = n === 1 ? 'Queda 1 ficha' : `Quedan ${n} fichas`;
    trabada.hidden = partida.estado !== 'trabada';
    zona.classList.toggle('esta-trabada', partida.estado === 'trabada');
    btnDeshacer.classList.toggle('sin-uso', !toques.length && !anteriores.length);

    let texto = mensaje;
    if (!texto) {
      if (!toques.length) texto = 'Toca una ficha libre. Las iguales se juntan en la bandeja.';
      else if (partida.estado === 'jugando' && sinSalida(partida)) texto = 'La bandeja está casi llena y no hay pareja libre. Puedes deshacer.';
    }
    aviso.textContent = texto;
  }

  // ---------- jugadas ----------

  function soltarEspera() {
    if (espera) { clearTimeout(espera); espera = null; }
    saliendo = null;
  }

  function tocarFicha(id) {
    if (terminado) return;
    soltarEspera();
    pistaEn = null; mensaje = '';
    const antes = partida;
    const r = tocar(partida, id);
    if (r.evento === 'no-jugando') return pintar();
    if (r.evento === 'no-libre') {
      mensaje = 'Esa ficha tiene otra encima. Toca una que esté libre.';
      sonido.no();
      return pintar();
    }
    toques.push(id);
    partida = r.partida;
    reloj.marcar();

    if (r.evento === 'junto' || r.evento === 'ganada') {
      // se muestra un momento la pareja en la bandeja antes de que se vaya
      const f = antes.fichas.find((o) => o.id === id);
      const lista = antes.enBandeja.slice();
      let pos = lista.length;
      for (let i = lista.length - 1; i >= 0; i--) if (lista[i].tipo === f.tipo) { pos = i + 1; break; }
      lista.splice(pos, 0, f);
      saliendo = { lista, ids: new Set(r.juntadas.map((j) => j.id)) };
      sonido.acierto();
      if (r.evento === 'ganada') {
        terminado = true;
        pintar();
        espera = setTimeout(terminar, 650);
        return;
      }
      espera = setTimeout(() => { saliendo = null; espera = null; pintar(); }, 480);
    } else if (r.evento === 'trabada') {
      sonido.no();
    } else {
      sonido.poner();
    }
    guardar();
    pintar();
  }

  function deshacer() {
    if (terminado) return;
    soltarEspera();
    pistaEn = null;
    if (toques.length) {
      toques.pop();
      mensaje = 'Listo, la ficha volvió a su lugar.';
    } else if (anteriores.length) {
      toques = anteriores.pop();
      mensaje = 'Listo, el tablero quedó como estaba antes de volver a empezar.';
    } else {
      mensaje = 'No hay nada que deshacer.';
      return pintar();
    }
    partida = armar();
    sonido.toque();
    reloj.marcar();
    if (toques.length || anteriores.length) guardar(); else ctx.progreso.borrarEnCurso('solitario');
    pintar();
  }

  function reiniciar() {
    if (terminado) return;
    soltarEspera();
    pistaEn = null;
    if (!toques.length) { mensaje = 'El tablero ya está como al principio.'; return pintar(); }
    anteriores.push(toques);
    toques = [];
    partida = armar();
    mensaje = 'El tablero quedó como al principio. Si no era lo que querías, toca «Deshacer».';
    sonido.toque();
    reloj.marcar();
    guardar();
    pintar();
  }

  function darPista() {
    if (terminado) return;
    soltarEspera();
    if (partida.estado === 'trabada') { mensaje = 'La bandeja está llena. Toca «Deshacer» para seguir.'; return pintar(); }
    const p = pedirPista(partida);
    if (!p) return;
    pistas++;
    pistaEn = p.id; mensaje = p.texto;
    btnDeshacer.classList.toggle('llamar', !!p.deshacer);
    if (p.deshacer) setTimeout(() => btnDeshacer.classList.remove('llamar'), 2400);
    sonido.acierto();
    reloj.marcar();
    if (toques.length || anteriores.length) guardar();
    pintar();
  }

  function terminar() {
    espera = null;
    const resultado = ctx.progreso.registrar('solitario', 'todos', nivel, { segundos: Math.max(1, reloj.segundos()), pistas });
    ctx.terminar({ juego: 'solitario', dificultad: 'todos', nivel, resultado });
  }

  pintar();
  return { nodo, salir: () => { if (espera && !terminado) soltarEspera(); guardar(); }, alVolver: () => reloj.retomar() };
}

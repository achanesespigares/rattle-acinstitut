// dosmundos.mjs · Visualizador de Rattle de AC Institut (anywidget para MyST / Jupyter Book 2)
// Recorre un programa línea a línea y enseña a la vez los dos mundos de Rattle:
//   · lo que corre: los valores, con una entrada concreta;
//   · lo que se demuestra: los hechos y las metas, para cualquier entrada.
// Los pasos están en datos/pasos/<archivo>.json (los escribe herramientas/pasos.py).
// Directiva:  {"archivo": "datos/pasos/04-contratos-1.json"}

const ESTILOS = `
.dm{
  --acento:#7A1F36; --suave:#F6F0EE; --oscuro:#5A1628; --banda:#6B6B6B; --filete:#9A9A9A; --fila:#D4D4D4;
  --fondo:#F4F4F4; --sub:#333; --tinta:#111; --si:#2D5A48; --sisuave:#E8F1EC; --amb:#7A4B00; --ambsuave:#FBF1DC;
  --titulo:"Montserrat","Helvetica Neue",Arial,sans-serif; --texto:"Arimo","Liberation Sans",Arial,sans-serif; --mono:"IBM Plex Mono",ui-monospace,Menlo,monospace;
  font:400 15px/1.55 var(--texto); color:var(--tinta); background:#fff;
  display:flex; flex-direction:column; gap:16px; padding:16px; border:1px solid var(--fila); border-radius:10px; margin:1.25rem 0;
}
.dm *{ box-sizing:border-box; }
.dm p{ margin:0; }
.dm-cab{ display:flex; justify-content:space-between; align-items:baseline; gap:10px; flex-wrap:wrap; }
.dm-tit{ font:700 18px/1.2 var(--titulo); }
.dm-etq{ font:600 12px/1 var(--titulo); color:var(--acento); border:1.5px solid var(--acento); border-radius:6px; padding:5px 8px; }
.dm-idea{ color:var(--sub); max-width:72ch; }
.dm{ container-type:inline-size; }
.dm-escena{ display:flex; flex-direction:column; gap:12px; }
.dm-col{ display:flex; flex-direction:column; gap:12px; min-width:0; }
.dm-paneles{ display:grid; grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr); gap:12px; align-items:start; }
.dm-paneles.solo{ grid-template-columns:minmax(0,1fr); }
@container (max-width:520px){ .dm-paneles{ grid-template-columns:minmax(0,1fr); } }
@container (min-width:900px){ .dm-escena{ display:grid; grid-template-columns:minmax(0,1.15fr) minmax(0,1fr); align-items:start; } .dm-paneles{ grid-template-columns:minmax(0,1fr); } }
.dm-caja{ border:2px solid var(--tinta); background:#fff; }
.dm-barra{ background:var(--acento); color:#fff; padding:7px 12px; font:600 13px/1.25 var(--titulo); display:flex; justify-content:space-between; gap:8px; }
.dm-barra span:first-child{ white-space:nowrap; }
.dm-barra span:last-child{ font-weight:500; opacity:.92; text-align:right; }
.dm-barra.negro{ background:var(--tinta); }
pre.dm-codigo{ margin:0; font:400 13.5px/1.75 var(--mono); overflow:auto; max-height:min(400px,52vh); position:relative; background:var(--fondo); padding:6px 0; border:0; border-radius:0; }
.dm .ln{ display:flex; white-space:pre; padding-right:12px; min-width:max-content; }
.dm .ln .no{ width:2.4ch; flex:none; text-align:right; color:var(--banda); margin:0 12px 0 8px; }
.dm .ln.activa{ background:color-mix(in srgb,var(--acento) 20%,#fff); }
.dm .ln.activa .no{ color:var(--tinta); font-weight:600; }
.dm .kw{ color:var(--acento); font-weight:600; }
.dm .cl{ color:#2B4C8C; font-weight:500; }
.dm .cm{ color:var(--banda); font-style:italic; }
.dm-narr{ min-height:5em; padding:10px 12px; background:var(--suave); }
.dm-narr code, .dm-idea code{ font:500 13.5px var(--mono); background:#fff; padding:0 3px; border-radius:3px; }
.dm-cuerpo{ padding:10px 12px; min-height:3.6em; }
.dm-vals{ display:flex; flex-wrap:wrap; gap:8px; }
.dm-val{ display:inline-flex; border:1px solid var(--filete); border-radius:4px; font:500 13.5px/1.5 var(--mono); overflow:hidden; }
.dm-val b{ background:var(--fondo); padding:2px 7px; font-weight:500; }
.dm-val i{ font-style:normal; padding:2px 8px; }
.dm-val.nueva{ border-color:var(--acento); } .dm-val.nueva i{ background:color-mix(in srgb,var(--acento) 18%,#fff); font-weight:600; }
.dm-nada{ color:var(--banda); }
.dm-sub{ font:600 13px/1.3 var(--titulo); color:var(--sub); margin:0 0 5px !important; }
.dm-sub + * + .dm-sub, .dm-metas-t{ margin-top:12px !important; }
.dm-hechos{ list-style:none; margin:0; padding:0; font:400 13.5px/1.6 var(--mono); }
.dm-hechos li{ padding:1px 6px; margin:0 -6px; border-radius:3px; overflow-wrap:anywhere; }
.dm-hechos li.nuevo{ background:var(--sisuave); color:#1d4335; font-weight:500; }
.dm-meta{ border:1.5px solid var(--amb); background:var(--ambsuave); border-radius:6px; padding:6px 10px; margin-bottom:6px; font:400 13.5px/1.55 var(--mono); overflow-wrap:anywhere; }
.dm-meta small{ display:flex; justify-content:space-between; gap:8px; flex-wrap:wrap; font:600 12px/1.5 var(--titulo); color:var(--amb); }
.dm-meta.ok{ border-color:var(--si); background:var(--sisuave); } .dm-meta.ok small{ color:var(--si); }
.dm-meta.mal{ border-color:#8E1B1B; background:#FBEAEA; } .dm-meta.mal small{ color:#8E1B1B; }
.dm-crudo{ margin:0; font:400 13px/1.55 var(--mono); white-space:pre-wrap; overflow-wrap:anywhere; background:none; padding:0; border:0; color:inherit; }
.dm-tapado{ padding:14px; border:1.5px dashed var(--filete); color:var(--sub); text-align:center; font:600 14px var(--titulo); border-radius:6px; }
.dm-mandos{ display:flex; gap:8px; align-items:center; flex-wrap:wrap; }
.dm-b{ font:600 14px/1 var(--titulo); color:var(--tinta); background:#fff; border:1px solid var(--tinta); border-radius:999px; padding:10px 15px; cursor:pointer; }
.dm-b:hover{ background:var(--suave); }
.dm-b:focus-visible{ outline:3px solid var(--acento); outline-offset:2px; }
.dm-b.prim{ background:var(--acento); border-color:var(--acento); color:#fff; }
.dm-b.prim:hover{ background:var(--oscuro); }
.dm-b:disabled{ opacity:.35; cursor:default; }
.dm-cuenta{ font:600 13px var(--titulo); color:var(--banda); }
.dm-toggle{ font:400 14px var(--texto); display:inline-flex; gap:6px; align-items:center; margin-left:auto; }
.dm:fullscreen{ overflow:auto; margin:0; border-radius:0; font-size:19px; padding:24px 32px; }
.dm:fullscreen pre.dm-codigo, .dm:fullscreen .dm-hechos, .dm:fullscreen .dm-meta, .dm:fullscreen .dm-val, .dm:fullscreen .dm-crudo{ font-size:18px; }
.dm:fullscreen pre.dm-codigo{ max-height:none; }
.dm:fullscreen .dm-tit{ font-size:26px; }
`;

const PLANTILLA = `
<div class="dm" tabindex="-1">
  <div class="dm-cab"><span class="dm-tit"></span><span class="dm-etq"></span></div>
  <p class="dm-idea"></p>
  <div class="dm-mandos">
    <button type="button" class="dm-b dm-atras" aria-label="Paso anterior">◀</button>
    <button type="button" class="dm-b prim dm-sigue">Paso ▶</button>
    <button type="button" class="dm-b dm-play">Reproducir</button>
    <button type="button" class="dm-b dm-proy" title="Pantalla completa, para clase">Proyectar</button>
    <span class="dm-cuenta"></span>
    <label class="dm-toggle"><input type="checkbox" class="dm-pred"> Modo predicción</label>
  </div>
  <div class="dm-escena">
    <div class="dm-col">
      <div class="dm-caja"><div class="dm-barra"><span class="dm-lengua">Rattle</span><span class="dm-donde"></span></div><pre class="dm-codigo"></pre></div>
      <p class="dm-narr" aria-live="polite"></p>
    </div>
    <div class="dm-paneles">
      <div class="dm-caja dm-corre"><div class="dm-barra negro"><span>Lo que corre</span><span class="dm-entrada"></span></div><div class="dm-cuerpo dm-memoria"></div></div>
      <div class="dm-caja"><div class="dm-barra"><span class="dm-t2">Lo que se demuestra</span><span class="dm-cual">para cualquier entrada</span></div><div class="dm-cuerpo dm-prueba"></div></div>
    </div>
  </div>
</div>`;

const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const md = t => String(t).split("`").map((s, i) => i % 2 ? "<code>" + esc(s) + "</code>"
  : esc(s).replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>").replace(/\*([^*]+)\*/g, "<i>$1</i>")).join("");
const CLAVES = /\b(pub|fn|let|mut|if|else|while|for|in|return|match|struct|enum|impl|unsafe|const|use|loop|abbrev|from|mod|record|elim)\b/g;
const CLAUSULAS = /(\b(?:requires|ensures|ghost|total_if|panics_only_if|always)\b|prove!|#\[[a-z_()A-Z]+\])/g;
function colorea(l) {
  const m = l.match(/^(.*?)(\/\/.*|-- .*)?$/);
  const trozos = (m[1] || "").split(CLAUSULAS).map((t, i) => i % 2 ? '<span class="cl">' + esc(t) + "</span>" : esc(t).replace(CLAVES, '<span class="kw">$1</span>')).join("");
  return trozos + (m[2] ? '<span class="cm">' + esc(m[2]) + "</span>" : "");
}

// El tema de MyST puede volver a montar el visualizador al desplazar la página: el paso se guarda aquí
const MEMO = new Map(), DATOS = new Map();

function pintaTodo(D, el, clave) {
  el.innerHTML = "<style>" + ESTILOS + "</style>" + PLANTILLA;
  const q = s => el.querySelector(s), raiz = q(".dm");
  const lineas = c => c.replace(/\n$/, "").split("\n"), L0 = lineas(D.codigo), P = D.pasos, N = P.length;
  q(".dm-tit").textContent = D.titulo; q(".dm-etq").textContent = D.etiqueta;
  q(".dm-idea").innerHTML = md(D.idea || "");
  if (D.lengua) q(".dm-lengua").textContent = D.lengua;
  if (D.entrada) q(".dm-entrada").textContent = "con " + D.entrada; else { q(".dm-corre").remove(); q(".dm-paneles").classList.add("solo"); }
  if (D.crudo) { q(".dm-t2").textContent = "Lo que dice AnTT"; q(".dm-cual").textContent = "salida real, recortada"; }
  let k = 0, oculto = false, timer = null;
  const ya = MEMO.get(clave);
  if (ya) { k = ya.k; oculto = ya.oculto; q(".dm-pred").checked = ya.pred; }

  function pinta() {
    const p = P[k], ant = k ? P[k - 1] : null, a = p.linea || 0, b = p.lineaFin || a;
    const L = p.codigo ? lineas(p.codigo) : L0;
    q(".dm-codigo").innerHTML = L.map((l, i) => '<span class="ln' + (i + 1 >= a && i + 1 <= b ? " activa" : "") + '"><span class="no">' + (i + 1) + '</span><span>' + (colorea(l) || " ") + "</span></span>").join("");
    const act = q(".dm-codigo .activa"), caja = q(".dm-codigo");
    if (act && caja.scrollHeight > caja.clientHeight) caja.scrollTop = act.offsetTop - caja.clientHeight / 3;
    q(".dm-donde").textContent = a ? (b > a ? "líneas " + a + " a " + b : "línea " + a) : "";
    q(".dm-narr").innerHTML = md(oculto ? (p.pregunta || "¿Qué cambiará en los paneles? Piénsalo y pulsa **Paso ▶**.") : p.nota);
    const mem = q(".dm-memoria"), pru = q(".dm-prueba");
    if (oculto) { if (mem) mem.innerHTML = '<div class="dm-tapado">¿Qué valores habrá?</div>'; pru.innerHTML = '<div class="dm-tapado">¿Qué se sabrá? ¿Qué faltará?</div>'; }
    else {
      if (mem) {
        const v = p.memoria || [], va = Object.fromEntries((ant && ant.memoria) || []);
        mem.innerHTML = v.length ? '<div class="dm-vals">' + v.map(([n, x]) => '<span class="dm-val' + (ant && va[n] !== x ? " nueva" : "") + '"><b>' + esc(n) + "</b><i>" + esc(x) + "</i></span>").join("") + "</div>"
          : '<p class="dm-nada">' + esc(p.sinmemoria || "Esta línea no se ejecuta: el contrato no llega al programa.") + "</p>";
      }
      if (p.crudo != null) pru.innerHTML = '<pre class="dm-crudo">' + esc(p.crudo) + "</pre>";
      else {
        const h = p.hechos || [], ha = (ant && ant.hechos) || [], m = p.metas || [];
        pru.innerHTML = '<p class="dm-sub">Lo que se sabe</p>' + (h.length ? '<ul class="dm-hechos">' + h.map(x => '<li class="' + (ant && !ha.includes(x) ? "nuevo" : "") + '">' + esc(x) + "</li>").join("") + "</ul>" : '<p class="dm-nada">Nada todavía.</p>') +
          '<p class="dm-sub dm-metas-t">Lo que falta por demostrar</p>' + (m.length ? m.map(x => '<div class="dm-meta ' + (x.e || "") + '"><small><span>' + esc(x.n) + "</span><span>" + (x.e === "ok" ? "✓ " + esc(x.por || "demostrada") : x.e === "mal" ? "✗ " + esc(x.por || "no se puede demostrar") : "abierta") + "</span></small>" + esc(x.t) + "</div>").join("") : '<p class="dm-nada">Nada en esta línea.</p>');
      }
    }
    MEMO.set(clave, { k, oculto, pred: q(".dm-pred").checked });
    q(".dm-cuenta").textContent = "Paso " + (k + 1) + " de " + N;
    q(".dm-atras").disabled = k === 0; q(".dm-sigue").disabled = k === N - 1 && !oculto;
  }
  const para = () => { clearInterval(timer); timer = null; q(".dm-play").textContent = "Reproducir"; };
  function avanza() { if (oculto) oculto = false; else if (k < N - 1) { k++; oculto = q(".dm-pred").checked; } pinta(); }
  q(".dm-sigue").addEventListener("click", () => { para(); avanza(); });
  q(".dm-atras").addEventListener("click", () => { para(); oculto = false; if (k) k--; pinta(); });
  q(".dm-pred").addEventListener("change", () => { oculto = false; pinta(); });
  q(".dm-play").addEventListener("click", () => {
    if (timer) return para();
    if (k === N - 1) { k = 0; pinta(); }
    q(".dm-play").textContent = "Pausa";
    timer = setInterval(() => { avanza(); if (oculto || k === N - 1) para(); }, 3200);
  });
  const proy = q(".dm-proy");
  if (!document.fullscreenEnabled || !raiz.requestFullscreen) proy.remove();
  else proy.addEventListener("click", () => { document.fullscreenElement || (raiz.getRootNode() || {}).fullscreenElement ? document.exitFullscreen() : raiz.requestFullscreen().then(() => raiz.focus()).catch(() => {}); });
  raiz.addEventListener("keydown", e => {
    if (e.target.matches("input") || e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === "ArrowRight") { e.preventDefault(); q(".dm-sigue").click(); }
    if (e.key === "ArrowLeft") { e.preventDefault(); q(".dm-atras").click(); }
  });
  pinta();
  return para;
}

function render({ model, el }) {
  const datos = model.get("datos"), archivo = model.get("archivo");
  if (datos) return pintaTodo(datos, el, archivo || datos.titulo);
  if (DATOS.has(archivo)) return pintaTodo(DATOS.get(archivo), el, archivo);
  el.textContent = "Cargando el visualizador…";
  let limpia = null;
  fetch(new URL("../" + archivo, import.meta.url))
    .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(D => { DATOS.set(archivo, D); limpia = pintaTodo(D, el, archivo); })
    .catch(e => { el.textContent = "No se ha podido cargar el visualizador (" + archivo + "): " + e.message; });
  return () => { if (limpia) limpia(); };
}
export default { render };

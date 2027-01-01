// narra.cjs · recorre cada visualizador en inglés, paso a paso, y guarda todo lo que se lee en él.
//
//   python3 en/construye.py && node en/comprobaciones/narra.cjs SALIDA.txt
//
// Avisa de lo que parece español y de un «undefined», y compara con el visualizador español: los mismos pasos, las mismas casillas
// pintadas (hechos nuevos, metas abiertas, cerradas y falsas) y las mismas cifras. SALIDA.txt lleva, en cada paso, solo lo que cambia.
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path"), http = require("http");
const EN = path.resolve(__dirname, ".."), RAIZ = path.resolve(EN, ".."), OBRA = path.join(EN, "_obra");
const salida = process.argv[2] || "/dev/null";
const RAROS = /[áéíóúñÁÉÍÓÚÑ¿¡«»]/, PALABRAS = /\b(el|la|los|las|del|una|unos|que|para|con|por|está|esta|este|sin|más|como|cuando|línea|paso|pasos|siguiente|vacío|valor|vale|se|su|undefined|NaN|programa|dentro|meta|metas|queda|suma|caso|rama)\b/;
const sirve = raiz => new Promise(ok => { const s = http.createServer((q, r) => { const f = path.join(raiz, decodeURIComponent(q.url.split("?")[0])); fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { "Content-Type": f.endsWith("mjs") ? "text/javascript" : f.endsWith("json") ? "application/json" : "text/html" }); r.end(e ? "" : b); }); }).listen(0, () => ok(s)); });
const visores = (dir, c) => [...fs.readFileSync(path.join(dir, c), "utf8").matchAll(/```\{anywidget\} (?:\.\.?)\/widgets\/(dosmundos|rutas)\.mjs\n(.*?)\n\s*```/gs)].map(m => [m[1], JSON.parse(m[2])]);
const recorre = (pag, base, w, d) => pag.evaluate(async ([base, w, d]) => {
  const m = await import(base + "/widgets/" + w + ".mjs"), espera = t => new Promise(r => setTimeout(r, t));
  const el = document.createElement("div"); document.body.innerHTML = ""; document.body.appendChild(el); el.style.width = "760px";
  m.default.render({ model: { get: k => d[k] }, el });
  const sigue = () => el.querySelector(".prim[class*=-sigue]"), out = { pasos: [], forma: [], fin: true };
  const lee = () => {
    const t = el.innerText.split("\n").map(x => x.trim()).filter(Boolean);
    const at = [...el.querySelectorAll("[aria-label], [title]")].map(e => "@" + (e.getAttribute("aria-label") || e.getAttribute("title")));
    out.pasos.push([...t, ...new Set(at)]);
    out.forma.push(["ln", "activa", "dm-val", "nueva", "nuevo", "dm-meta", "ok", "mal", "dm-nada", "dm-tapado", "dm-crudo"].map(c => c + el.querySelectorAll("." + c).length).join(" "));
  };
  if (w === "rutas") { for (const b of el.querySelectorAll("button")) { b.click(); lee(); } return out; }
  for (let i = 0; i < 150 && !sigue(); i++) await espera(20);
  if (!sigue()) return { pasos: [["ERROR " + el.innerText]], forma: [], fin: false };
  lee();
  let n = 0;
  while (!sigue().disabled && n++ < 300) { sigue().click(); lee(); }
  if (!sigue().disabled) out.fin = false;
  const atras = el.querySelector("[class*=-atras]"), pred = el.querySelector("input[type=checkbox]");     // el modo predicción: lo que tapa
  for (let i = 0; i < 99; i++) atras.click();
  pred.click();
  n = 0;
  while (!sigue().disabled && n++ < 600) { sigue().click(); lee(); }
  return out;
}, [base, w, d]).catch(e => ({ pasos: [["ERROR " + e.message]], forma: [], fin: false }));
(async () => {
  const [si, se] = [await sirve(OBRA), await sirve(RAIZ)], nav = await chromium.launch(), pi = await nav.newPage(), pe = await nav.newPage(), vistos = [];
  for (const [p, s] of [[pi, si], [pe, se]]) { await p.goto(`http://127.0.0.1:${s.address().port}/index.md`); p.on("pageerror", e => vistos.push("pageerror " + e.message)); }
  let todo = "", n = 0, v = 0;
  const caps = d => ["index.md", ...fs.readdirSync(path.join(d)).filter(f => /^\d\d/.test(f)).sort()];
  const [ei, ee] = [caps(path.join(EN, "chapters")), caps(path.join(RAIZ, "capitulos"))];
  const cifras = l => (l.join(" | ").match(/\d+/g) || []).sort().join(" ");
  for (const [i, cap] of ei.entries()) {
    const a = visores(i ? path.join(EN, "chapters") : EN, cap), b = visores(i ? path.join(RAIZ, "capitulos") : RAIZ, ee[i]);
    if (a.length !== b.length) vistos.push(`${cap}: ${b.length} visualizadores en español y ${a.length} en inglés`);
    for (const [j, [w, d]] of a.entries()) {
      const nombre = (d.archivo || cap + " · " + w).replace(/^.*\/|\.json/g, "");
      const x = await recorre(pi, `http://127.0.0.1:${si.address().port}`, w, d), y = await recorre(pe, `http://127.0.0.1:${se.address().port}`, b[j][0], b[j][1]);
      v++; n += x.pasos.length;
      const avisa = t => vistos.push(nombre + ": " + t.slice(0, 300));
      if (!x.fin) avisa("no llega al final");
      if (x.pasos.length !== y.pasos.length) avisa(`${y.pasos.length} pasos en español y ${x.pasos.length} en inglés`);
      else x.pasos.forEach((p, k) => {
        if (cifras(p) !== cifras(y.pasos[k])) avisa(`paso ${k}: otras cifras · ${cifras(y.pasos[k])} → ${cifras(p)}`);
        if (x.forma[k] !== y.forma[k]) avisa(`paso ${k}: otra forma · ${y.forma[k]} → ${x.forma[k]}`);
      });
      todo += `\n════ ${nombre}\n`;
      let antes = new Set();
      x.pasos.forEach((p, k) => { todo += `▸ ${k} · ` + p.filter(l => !antes.has(l)).join(" | ") + "\n"; antes = new Set(p); });
      for (const t of new Set(x.pasos.flat())) if (/^ERROR/.test(t) || RAROS.test(t) || PALABRAS.test(t)) avisa("¿español? " + t);
    }
  }
  fs.writeFileSync(salida, todo);
  const u = [...new Set(vistos)]; u.slice(0, 90).forEach(x => console.log("✗", x));
  console.log(`${v} visualizadores, ${n} pasos, ${u.length} con algo que mirar`);
  await nav.close(); si.close(); se.close(); process.exitCode = u.length ? 1 : 0;
})();

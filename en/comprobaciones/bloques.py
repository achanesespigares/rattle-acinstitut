"""bloques.py · los bloques de código de cada capítulo en inglés son los del español con otros nombres, y salen de los programas comprobados.

    python3 en/comprobaciones/bloques.py

1. Cada bloque, signo a signo, es el español con los nombres de en/nombres.txt y los comentarios de en/textos/codigo.txt.
2. El código entre comillas invertidas que va en las frases, también, salvo lo de APARTE.
3. Cada bloque de AnTT está en en/antt/src (lo que se pasó por AnTT, con otros nombres), salvo los que piden el compilador.
4. Cada función de Rust del libro hace lo mismo que la suya de en/rust/programs.rs, quitando el contrato.
"""
import re
import sys
from collections import Counter
from pathlib import Path

EN = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EN))
sys.dont_write_bytecode = True
import codigo  # noqa: E402

RAIZ = EN.parent
# lo que cambia a propósito en el código suelto de una frase: (capítulo, en español ya con los nombres cambiados, en inglés)
APARTE = {
    ("16", "ensures nombre { Q }", "ensures name { Q }"), ("16", "ghost nombre: { P },", "ghost name: { P },"),
    ("16", "grind (lema)", "grind (lemma)"), ("16", "rw igualdad", "rw equality"), ("16", "?nombre", "?name"),
    ("16", "bazel run //PAQUETE:NOMBRE.dev", "bazel run //PACKAGE:NAME.dev"), ("16", "… -- --only PREFIJO", "… -- --only PREFIX"),
    ("16", "bazel build //PAQUETE", "bazel build //PACKAGE"), ("16", "antt check --allow-holes FICHERO", "antt check --allow-holes FILE"),
    ("08", "grind (lema1, lema2)", "grind (lemma1, lemma2)"),
    ("17", "herramientas/antt/src", "en/antt/src"), ("17", "herramientas/rust/programas.rs", "en/rust/programs.rs"),
    ("17", "computed", None),                       # en inglés no hay que decir cómo se traduce
    # una frase aclarada o corregida, que nombra algo de más o cambia de ejemplo (en/diferencias.txt)
    ("04", None, "larger"), ("05", None, "below_end"), ("06", "above limit xs", "largest xs"), ("06", None, "cond"), ("07", "grind", "grind_qf"),
    ("09", None, "count"), ("09", None, "n"), ("11", None, "Even"),
    ("01", "low < high", "high"), ("03", None, "tests/first_programs"), ("15", None, "drop_left"),
}
mal = []


def bloques(t):
    t = re.sub(r"^(`{3,}|:{3,})\{anywidget\}.*?^\1\s*$", "", t, flags=re.S | re.M)
    return [(m[2].strip(), re.sub(rf"(?m)^{m[1]}", "", m[3])) for m in re.finditer(r"^([ ]*)```(?!\{)([^\n]*)\n(.*?)^\1```", t, re.S | re.M)]


def sueltos(t):
    t = re.sub(r"^([ ]*)(`{3,}).*?^\1\2\s*$", "", t, flags=re.S | re.M)
    return re.findall(r"`([^`\n]+)`", t)


def junto(s):
    return re.sub(r"\s+", " ", s).strip()


es = {p.name[:2]: p for p in (RAIZ / "capitulos").glob("*.md")}
fuentes = junto("\n".join(p.read_text(encoding="utf-8") for p in sorted((EN / "antt" / "src").glob("*.antt"))))
rust = (EN / "rust" / "programs.rs").read_text(encoding="utf-8")
funciones = {m[1]: junto(m[0]) for m in re.finditer(r"^fn (\w+)(?:[^\n]*\}$|[^\n]*\n.*?^\})", rust, re.S | re.M) if m[1] != "main"}
n = Counter()
for p in sorted((EN / "chapters").glob("*.md")):
    cap = p.name[:2]
    a, b = es[cap].read_text(encoding="utf-8"), p.read_text(encoding="utf-8")
    A, B = bloques(a), bloques(b)
    if len(A) != len(B):
        mal.append(f"{p.name}: {len(A)} bloques en español y {len(B)} en inglés")
    for i, ((la, x), (lb, y)) in enumerate(zip(A, B), 1):
        n["bloques"] += 1
        if la != lb or codigo.traduce(x, cap) != y:
            mal.append(f"{p.name}, bloque {i}:\n{codigo.traduce(x, cap)}\n── y en inglés:\n{y}")
        if lb == "antt" and not re.search(r"needs|given|known|now\.|ruleset|default_tactic|\?\)", y):
            cuerpo = "\n\n".join(z for z in re.split(r"\n\s*\n", y) if not z.startswith("from "))
            for trozo in re.split(r"\n\s*\n", cuerpo):
                n["definiciones de AnTT"] += 1
                if junto(trozo) not in fuentes:
                    mal.append(f"{p.name}, bloque {i}: no está en en/antt/src:\n{trozo}")
        if lb in ("rust", "rattle"):
            for m in re.finditer(r"(?:#\[total\]\n)?^(?:pub )?fn (\w+)\(.*?^\}", y, re.S | re.M):
                limpia = re.sub(r"(?m)^\s*(?:#!?\[.*|requires .*|ensures .*)\n", "", m[0]).replace("pub fn", "fn")
                limpia = junto(limpia)
                nombre = "middle_bad" if m[1] == "middle" and "(low + high) / 2" in limpia else m[1]
                if nombre in funciones:
                    n["funciones de Rust"] += 1
                    if limpia.replace("fn middle(", f"fn {nombre}(") != funciones[nombre]:
                        igual = re.sub(r"\s", "", limpia).replace("fnmiddle(", f"fn{nombre}(") == re.sub(r"\s", "", funciones[nombre])
                        if not igual and (cap, nombre) != ("04", "max"):      # el «max» que devuelve 255, a propósito
                            mal.append(f"{p.name}: {nombre} no es la misma que en programs.rs: {limpia}")
    ca, cb = Counter(codigo.traduce(x, cap) for x in sueltos(a)), Counter(sueltos(b))
    for c, x, y in APARTE:
        if c == cap and y is None:
            del ca[x]
        elif c == cap and x is None:
            cb[y] -= 1
        elif c == cap:
            k = min(ca[x], cb[y], 1) if cap != "16" else min(ca[x], cb[y])
            ca[x] -= k
            cb[y] -= k
    if +ca != +cb:
        for x in (ca - cb):
            mal.append(f"{p.name}: solo en español ({(ca - cb)[x]}): `{x}`")
        for x in (cb - ca):
            mal.append(f"{p.name}: solo en inglés ({(cb - ca)[x]}): `{x}`")
    n["trozos de código en las frases"] += sum(Counter(sueltos(b)).values())
print("\n".join(mal))
print(" · ".join(f"{v} {k}" for k, v in n.items()))
raise SystemExit(f"{len(mal)} diferencias" if mal else 0)

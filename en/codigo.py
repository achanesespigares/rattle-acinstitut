"""codigo.py · los programas del libro en inglés: los del español con otros nombres (en/nombres.txt) y sus comentarios (en/textos/codigo.txt).

    python3 en/codigo.py            comprueba las dos tablas
    traduce(texto, "09")            un programa, un bloque de un capítulo o lo que grabó AnTT, con los nombres de ese capítulo
    fuentes()                       {ruta dentro de en/: texto} de las definiciones de AnTT, el programa de Rust y check.sh

Un nombre de AnTT es todo lo que hay entre espacios y paréntesis: «n+n», junto, es un nombre. Un nombre solo se cambia entero.
"""
import re
from pathlib import Path

EN = Path(__file__).resolve().parent
RAIZ = EN.parent
SEP = "⟹"
# lo que separa nombres. El punto separa los campos y los módulos (libro.Contratos); el guion y el guion bajo son parte del nombre
CORTE = r"[\s(){}\[\],.;:`?&*|\"'<>=+/$!]"


def tabla(ruta, cap):
    """Las parejas que valen en el capítulo «cap» (None, ninguno en particular)."""
    d = {}
    for l in ruta.read_text(encoding="utf-8").split("\n"):
        if SEP not in l or l.startswith("# ") and l.count(SEP) != 1:
            continue
        m = re.match(r"\[(\d\d)\] ", l)
        if m and m[1] != cap:
            continue
        a, b = (l[m.end():] if m else l).split(SEP)
        if d.setdefault(a, b) != b:
            raise SystemExit(f"{ruta.name}: «{a}» está dos veces")
    return d


def traduce(s, cap=None, comentarios=True):
    if comentarios:
        for a, b in sorted(tabla(EN / "textos" / "codigo.txt", cap).items(), key=lambda p: -len(p[0])):
            s = s.replace(a, b)
    nombres = tabla(EN / "nombres.txt", cap)
    usados = {n for n in nombres if re.search(rf"(?<!{CORTE[:-1]}^]){re.escape(n)}" if False else rf"(?:^|(?<={CORTE})){re.escape(n)}(?=$|{CORTE})", s)}
    # uno a uno: dos nombres de este programa no acaban en el mismo, ni en uno que ya estuviera
    fuera = [n for n in usados if re.search(rf"(?:^|(?<={CORTE})){re.escape(nombres[n])}(?=$|{CORTE})", s)]
    if fuera and not comentarios:
        raise SystemExit(f"{fuera} se traduce con un nombre que ya está en el programa: {s[:200]}")
    if usados:
        s = re.sub(rf"(?:^|(?<={CORTE}))({'|'.join(sorted(map(re.escape, usados), key=len, reverse=True))})(?=$|{CORTE})", lambda m: nombres[m[1]], s)
    return s


def definiciones(s):
    """Las definiciones de un .antt, una a una: sin los comentarios ni los «use»."""
    s = re.sub(r"(?m)^(--[^\n]*|from [^\n]*(\n[ ]+[^\n]*)*)\n", "", s)
    return [x.strip("\n") for x in re.split(r"\n\s*\n", s) if x.strip()]


def fuentes():
    out = {}
    for p in sorted((RAIZ / "herramientas" / "antt" / "src").glob("*.antt")):
        out[f"antt/src/{tabla(EN / 'nombres.txt', None).get(p.stem, p.stem)}.antt"] = traduce(p.read_text(encoding="utf-8"))
    out["antt/antt-project.json"] = traduce((RAIZ / "herramientas" / "antt" / "antt-project.json").read_text(encoding="utf-8"))
    out["rust/programs.rs"] = traduce((RAIZ / "herramientas" / "rust" / "programas.rs").read_text(encoding="utf-8"))
    out["check.sh"] = traduce((RAIZ / "herramientas" / "comprobar.sh").read_text(encoding="utf-8"))
    return out


if __name__ == "__main__":
    for r, t in fuentes().items():
        print("═══", r, "\n" + t)

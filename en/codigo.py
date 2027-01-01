"""codigo.py · los programas del libro en inglés: los del español con otros nombres (en/nombres.txt) y sus comentarios (en/textos/codigo.txt).

    python3 en/codigo.py            enseña los programas en inglés (no escribe nada: lo hace construye.py --programas)
    traduce(texto, "09")            un programa, un bloque de un capítulo o lo que grabó AnTT, con los nombres de ese capítulo
    fuentes()                       {ruta dentro de en/: texto} de las definiciones de AnTT, el programa de Rust y check.sh

En AnTT un nombre es todo lo que va entre espacios y paréntesis (se-conserva-si, get_elem?), así que solo se cambia entero. El cambio es
uno a uno en cada definición: dos nombres no acaban siendo el mismo, ni uno que ya estuviera. Para AnTT son, entonces, el mismo programa.
"""
import re
from pathlib import Path

EN = Path(__file__).resolve().parent
RAIZ = EN.parent
SEP = "⟹"
CORTE = r"[\s(){}\[\],.;:`?&*|\"'<>=+/$!]"                 # lo que separa dos nombres; el punto, también: libro.Contratos


def tabla(ruta, cap):
    """Las parejas que valen en el capítulo «cap» (con None, las que no llevan capítulo)."""
    d = {}
    for l in ruta.read_text(encoding="utf-8").split("\n"):
        if l.count(SEP) != 1:
            continue
        m = re.match(r"\[(\d\d)\] ", l)
        if m and m[1] != cap:
            continue
        a, b = (l[m.end():] if m else l).split(SEP)
        if d.setdefault(a, b) != b:
            raise SystemExit(f"{ruta.name}: «{a}» está dos veces")
    return d


def cambia(s, nombres):
    """Cambia cada nombre entero, todos a la vez."""
    if not nombres:
        return s
    todos = "|".join(sorted(map(re.escape, nombres), key=len, reverse=True))
    return re.sub(rf"(?:^|(?<={CORTE}))({todos})(?=$|{CORTE})", lambda m: nombres[m[1]], s)


def traduce(s, cap=None):
    for a, b in sorted(tabla(EN / "textos" / "codigo.txt", cap).items(), key=lambda p: -len(p[0])):
        s = s.replace(a, b)
    return cambia(s, tabla(EN / "nombres.txt", cap))


def uno_a_uno(s, donde, cap=None):
    """Se para si, en esta definición, el cambio junta dos nombres o pisa uno que ya estaba."""
    s = re.sub(r"(?m)(^|\s)(--|//) .*$", "", s)                # los comentarios no cuentan
    piezas = set(re.split(CORTE, s)) - {""}
    nombres = {a: b for a, b in tabla(EN / "nombres.txt", cap).items() if a in piezas}
    if len(set(nombres.values())) != len(nombres) or set(nombres.values()) & (piezas - set(nombres)):
        raise SystemExit(f"{donde}: el cambio de nombres no es uno a uno: {nombres}")
    vuelta = cambia(cambia(s, nombres), {b: a for a, b in nombres.items()})
    if vuelta != s:
        raise SystemExit(f"{donde}: al deshacer el cambio de nombres no sale el programa español")
    return nombres


def fuentes():
    out, modulos = {}, tabla(EN / "nombres.txt", None)
    for p in sorted((RAIZ / "herramientas" / "antt" / "src").glob("*.antt")):
        t = p.read_text(encoding="utf-8")
        for trozo in re.split(r"\n\s*\n", t):                     # cada definición, por su cuenta: los nombres de una no se ven en otra
            uno_a_uno(trozo, p.name)
        out[f"antt/src/{modulos.get(p.stem, p.stem)}.antt"] = traduce(t)
    out["antt/antt-project.json"] = traduce((RAIZ / "herramientas" / "antt" / "antt-project.json").read_text(encoding="utf-8"))
    t = (RAIZ / "herramientas" / "rust" / "programas.rs").read_text(encoding="utf-8")
    uno_a_uno(t, "programas.rs")
    out["rust/programs.rs"] = traduce(t)
    out["check.sh"] = traduce((RAIZ / "herramientas" / "comprobar.sh").read_text(encoding="utf-8"))
    return out


if __name__ == "__main__":
    for r, t in fuentes().items():
        print("═══", r, "\n" + t)

"""construye.py · monta el libro en inglés en en/_obra y, con --web, lo construye con MyST en /en.

    python3 en/construye.py              capítulos, figuras, visualizadores y pasos (sin web)
    python3 en/construye.py --web        además, la web en en/_obra/_build/html, lista para copiar a /en
    python3 en/construye.py --programas  vuelve a escribir en/antt, en/rust y en/check.sh con las tablas (si ha cambiado el original)
    ANTT=/ruta/a/rattle/antt python3 en/construye.py --antt
                                         pasa por AnTT los programas en inglés y los compara con los paneles «real output»

Los pasos de los visualizadores los escribe el programa del libro, herramientas/pasos.py, con sus frases en inglés: los valores se vuelven a
simular cada vez. Los paneles con lo que contesta AnTT (capítulos 8 y 10) no se pueden grabar sin él, que pide compilar el repositorio de Rattle.
Ningún resultado se escribe a mano: salen de la grabación española, con los nombres cambiados uno a uno (codigo.py), y herramientas/trazar.py
los monta igual que los suyos. Si un programa inglés no es el español con esos nombres, se para.
"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

EN = Path(__file__).resolve().parent
RAIZ, OBRA = EN.parent, EN / "_obra"
sys.path.insert(0, str(EN))
sys.dont_write_bytecode = True
import codigo  # noqa: E402

CON_TABLA = ["widgets/dosmundos.mjs", "widgets/rutas.mjs", "estilo/mapa-camino.svg", "estilo/mapa-libro.svg", "herramientas/pasos.py", "herramientas/trazar.py"]
TITULO_A_FONDO = 'content:"A fondo"', 'content:"In depth"'
GRABADOS = {"08-metas-1": "08-goals-1", "10-induccion-1": "10-induction-1"}        # los paneles con la salida de AnTT
ACEPTADO = "Aceptado: no queda ninguna meta.\n"                                   # lo escribe trazar.py cuando AnTT no dice nada


def corre(*a, **k):
    subprocess.run([str(x) for x in a], check=True, **k)


def al_dia(guarda):
    """en/antt, en/rust y en/check.sh tienen que ser los del español con otros nombres."""
    viejos = [r for r, t in codigo.fuentes().items() if not (EN / r).exists() or (EN / r).read_text(encoding="utf-8") != t]
    sobran = [str(p.relative_to(EN)) for p in (EN / "antt").rglob("*.antt") if str(p.relative_to(EN)) not in codigo.fuentes()]
    if guarda:
        for r in viejos:
            (EN / r).parent.mkdir(parents=True, exist_ok=True)
            (EN / r).write_text(codigo.fuentes()[r], encoding="utf-8")
        for r in sobran:
            (EN / r).unlink()
        print(f"{len(viejos)} programas nuevos o cambiados")
    elif viejos or sobran:
        raise SystemExit("ha cambiado el original o una tabla; hay que pasar --programas: " + ", ".join(viejos + sobran))


def grabado():
    """{programa en inglés: (código de salida, lo que contestó AnTT)}, a partir de la grabación española."""
    d = {}
    for es in GRABADOS:
        for p in json.loads((RAIZ / "datos" / "pasos" / f"{es}.json").read_text(encoding="utf-8"))["pasos"]:
            nombres = codigo.uno_a_uno(p["codigo"], es)
            crudo = p["crudo"].replace("(calculado: ", "(computed: ")
            r = codigo.cambia(crudo, nombres)
            if codigo.cambia(r, {b: a for a, b in nombres.items()}) != crudo:
                raise SystemExit(f"{es}: al deshacer el cambio de nombres no sale la grabación española")
            d[codigo.cambia(p["codigo"], nombres)] = (0, "") if p["crudo"] == ACEPTADO else (1, r)
    return d


def paneles(de_verdad):
    """Ejecuta herramientas/trazar.py, ya en inglés. Sin AnTT, contesta la grabación española con los nombres cambiados."""
    f = OBRA / "herramientas" / "trazar.py"
    s = f.read_text(encoding="utf-8")
    if not de_verdad:
        sitio = "def traza(nombre, titulo,"
        if s.count(sitio) != 1:
            raise SystemExit("herramientas/trazar.py: ya no está la función traza()")
        s = s.replace(sitio, "antt = GRABADO\n" + sitio)
        respuestas = grabado()

        def contesta(texto):
            if texto not in respuestas:
                raise SystemExit("en/textos/trazar.py.txt: este programa no es el español con los nombres de en/nombres.txt:\n" + texto)
            return respuestas[texto]
        os.environ.setdefault("ANTT", "/no/hace/falta")
        exec(compile(s, str(f), "exec"), {"__file__": str(f), "__name__": "trazar", "GRABADO": contesta, "print": lambda *a: None})
    else:
        corre(sys.executable, f, env={**os.environ}, stdout=subprocess.DEVNULL)
    return {n: json.loads((OBRA / "datos" / "pasos" / f"{n}.json").read_text(encoding="utf-8")) for n in GRABADOS.values()}


def monta():
    al_dia(False)
    shutil.rmtree(OBRA, ignore_errors=True)
    OBRA.mkdir()
    shutil.copytree(EN / "chapters", OBRA / "chapters")
    for f in ("index.md", "myst.yml"):
        shutil.copy(EN / f, OBRA / f)
    shutil.copytree(RAIZ / "estilo", OBRA / "estilo")
    css = OBRA / "estilo" / "ac-institut.css"
    texto = css.read_text(encoding="utf-8")
    if texto.count(TITULO_A_FONDO[0]) != 1:
        raise SystemExit("estilo/ac-institut.css: ya no está la cápsula «A fondo»")
    css.write_text(texto.replace(*TITULO_A_FONDO) + (EN / "estilo-en.css").read_text(encoding="utf-8"), encoding="utf-8")
    (OBRA / "node_modules").symlink_to(RAIZ / "node_modules")
    shutil.copy(RAIZ / "package.json", OBRA)
    corre(sys.executable, EN / "traduce.py", *[x for f in CON_TABLA for x in (RAIZ / f, EN / "textos" / f"{Path(f).name}.txt", OBRA / f)])
    shutil.copytree(EN / "antt", OBRA / "herramientas" / "antt")
    corre(sys.executable, OBRA / "herramientas" / "pasos.py", stdout=subprocess.DEVNULL)
    paneles(False)
    # todo lo que piden los capítulos tiene que estar, y lo que enlazan del repositorio del libro, también
    rotos = []
    for c in sorted((EN / "chapters").glob("*.md")):
        t = c.read_text(encoding="utf-8")
        rotos += [f"{c.name}: {a}" for a in re.findall(r'"archivo":"([^"]+)"', t) if not (OBRA / a).exists()]
        rotos += [f"{c.name}: {a}" for a in re.findall(r"`(en/[\w./-]+)`", t) if not (RAIZ / a).exists()]
    pedidos = {a for c in (EN / "chapters").glob("*.md") for a in re.findall(r'"archivo":"([^"]+)"', c.read_text(encoding="utf-8"))}
    rotos += [f"ningún capítulo enseña {p.name}" for p in (OBRA / "datos" / "pasos").glob("*.json") if f"datos/pasos/{p.name}" not in pedidos]
    if rotos:
        raise SystemExit("archivos que no están: " + ", ".join(rotos))


if __name__ == "__main__":
    if "--programas" in sys.argv:
        al_dia(True)
    monta()
    if "--antt" in sys.argv:
        if "ANTT" not in os.environ or not Path(os.environ["ANTT"], "target/release/antt").exists():
            raise SystemExit("falta ANTT=/ruta/a/rattle/antt, con AnTT ya compilado")
        deducidos = {n: json.loads((OBRA / "datos" / "pasos" / f"{n}.json").read_text(encoding="utf-8")) for n in GRABADOS.values()}
        reales = paneles(True)
        mal = [f"{n}, paso {i + 1}:\n{b['crudo']}\n── y el libro dice:\n{a['crudo']}" for n in reales
               for i, (a, b) in enumerate(zip(deducidos[n]["pasos"], reales[n]["pasos"])) if a != b]
        if mal:
            raise SystemExit("AnTT no contesta lo mismo que el libro:\n" + "\n".join(mal))
        print("AnTT contesta lo mismo que dice el libro")
    if "--web" in sys.argv:
        corre(RAIZ / "node_modules" / ".bin" / "myst", "build", "--html", cwd=OBRA, env={**os.environ, "BASE_URL": "/en"})
        shutil.copytree(OBRA / "datos", OBRA / "_build" / "html" / "datos")

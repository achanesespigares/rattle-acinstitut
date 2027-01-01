#!/usr/bin/env python3
"""Pasa por AnTT cada versión de una demostración y guarda lo que contesta en datos/pasos/.

    ANTT=/ruta/a/rattle/antt python3 herramientas/trazar.py

Se recorta de la salida lo que no hace falta para leerla (las aclaraciones entre paréntesis).
"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile
RAIZ = pathlib.Path(__file__).resolve().parent.parent
ANTT = pathlib.Path(os.environ["ANTT"]); BIN = ANTT / "target/release/antt"
AQUI = RAIZ / "herramientas/antt"
IMPORTA = """from Prim.Native.Nat use ℕ, ◌+◌, ◌<◌, ◌/◌, ◌≤◌
from std.List use List, [], ◌++◌, ◌∷◌
from std.Logic use inl, inr, ◌⊎◌
from std.Path use ◌≡◌
from libro.Contratos use larger
from libro.Especificaciones use total

"""
def recorta(t):
    t = re.sub(r"^.*(for each goal above:|declaration\(s\) admitted|warning: ).*\n?", "", t, flags=re.M)
    t = re.sub(r"  \((matched by|unfolded|`)[^\n]*", "", t)               # aclaraciones largas
    t = re.sub(r"\s*\(computed: ([^\n]*?)\)(  \(`[^\n]*)?$", r"\n    (calculado: \1)", t, flags=re.M)
    t = re.sub(r"src/Prueba\.antt:\d+:\d+: ", "", t)
    t = re.sub(r"\n  `grind` with the same list[^\n]*", "", t)
    t = re.sub(r" It read \d+ hypotheses about numbers\.| It passed over \d+ in reach that it does not read\.", "", t)
    return re.sub(r"\n(goal \?)", r"\n\n\1", t).strip()
def antt(texto):
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); shutil.copytree(AQUI / "src", d / "src")
        (d / "antt-project.json").write_text((AQUI / "antt-project.json").read_text().replace("RUTA_ANTT", str(ANTT)))
        (d / "src/Prueba.antt").write_text(IMPORTA + texto)
        with open(d / "src/Lib.antt", "a") as f: f.write("pub mod Prueba\n")
        r = subprocess.run([BIN, "check", "--allow-holes", "src/Prueba.antt"], cwd=d, capture_output=True, text=True)
        s = re.sub(r"\(to paste this[^\n]*\n?", "", r.stdout + r.stderr)
        return r.returncode, recorta(s)
def traza(nombre, titulo, etiqueta, idea, versiones):
    pasos = []
    for texto, linea, nota in versiones:
        cod, sal = antt(texto)
        pasos.append(dict(linea=linea, nota=nota, codigo=texto, crudo=sal if cod or "goal" in sal else "Aceptado: no queda ninguna meta.\n" ))
        print("──", nombre, "código", cod, "\n" + pasos[-1]["crudo"])
    (RAIZ / "datos/pasos" / f"{nombre}.json").write_text(json.dumps(dict(titulo=titulo, etiqueta=etiqueta, idea=idea, lengua="AnTT", crudo=True, codigo=versiones[-1][0], pasos=pasos), ensure_ascii=False, indent=1), "utf-8")

F = "returns : (x y r : ℕ)\n    → ((x < y) × (r ≡ y)) ⊎ ((y ≤ x) × (r ≡ x))\n    → r ≡ larger x y\n"
traza("08-metas-1", "La meta de max, a mano", "elim · grind",
 "Dentro de los puntos de interrogación está lo que falta. AnTT contesta qué se sabe y qué se pide en cada uno.", [
 (F + "returns x y r rama = ?\n", 4, "Un `?` es un hueco. Encima de `⊢` está lo que se sabe. `rama` cuenta lo que pasó en el `if`: o bien `x < y` y el resultado es `y`, o bien `y ≤ x` y es `x`."),
 (F + "returns x y r rama = elim rama [\n    inl sube ↦ ?una\n  | inr baja ↦ ?otra ]\n", 5, "`elim` parte `rama` en sus dos casos, como un `match`. Ahora hay dos huecos con nombre, y en cada uno se sabe **qué** rama se tomó."),
 (F + "returns x y r rama = elim rama [\n    inl sube ↦ grind\n  | inr baja ↦ ?otra ]\n", 5, "`grind` cierra el primero: con `x < y`, `larger x y` es `y`, y `r` también."),
 (F + "returns x y r rama = elim rama [\n    inl sube ↦ grind\n  | inr baja ↦ grind ]\n", 6, "Y el segundo. AnTT acepta la definición: esto es una demostración."),
])
T = "total-append : (xs ys : List ℕ)\n    → total (xs ++ ys) ≡ total xs + total ys\n"
traza("10-induccion-1", "La suma de dos listas juntas", "inducción",
 "Sumar dos listas pegadas da lo mismo que sumarlas por separado. AnTT enseña por qué hace falta la inducción.", [
 (T + "total-append xs ys = omega\n", 3, "Primer intento: que lo haga la táctica. No puede. Para `omega`, `total xs` es un número desconocido, y propone valores que romperían la igualdad."),
 (T + "total-append [] ys = ?vacia\ntotal-append (x ∷ xs) ys = ?paso\n", 3, "Se separan los dos casos de la primera lista. Ahora `total` **puede calcular**: fíjate en las líneas «calculado». La primera meta es `total ys` = 0 + `total ys`."),
 (T + "total-append [] ys = omega\ntotal-append (x ∷ xs) ys = omega\n", 4, "El caso vacío ya está. En el otro, `omega` sigue sin relacionar `total (xs ++ ys)` con `total xs`: eso es justo lo que se quiere demostrar, para una lista más corta."),
 (T + "total-append [] ys = omega\ntotal-append (x ∷ xs) ys =\n    let ih = total-append xs ys in ?\n", 5, "Se llama a la propia demostración con `xs`, que es más corta. `ih` es la **hipótesis de inducción**, y aparece entre lo que se sabe."),
 (T + "total-append [] ys = omega\ntotal-append (x ∷ xs) ys = omega (total-append xs ys)\n", 4, "Con ese hecho en la mano, queda una suma: `omega` la cierra. Dos líneas demuestran el resultado para todas las listas."),
])

"""pasos.py · los pasos de cada visualizador, en los dos idiomas: los mismos pasos, líneas, valores, hechos y metas.

    python3 en/construye.py && python3 en/comprobaciones/pasos.py
"""
import json
import re
from pathlib import Path

EN = Path(__file__).resolve().parent.parent
RAIZ = EN.parent
mal, n = [], 0


def pedidos(carpeta):
    return [a for p in sorted(carpeta.glob("*.md")) for a in re.findall(r'"archivo":"([^"]+)"', p.read_text(encoding="utf-8"))]


def cifras(x):
    return sorted(re.findall(r"\d+", json.dumps(x, ensure_ascii=False)))


ES, IN = pedidos(RAIZ / "capitulos"), pedidos(EN / "chapters")
if len(ES) != len(IN):
    raise SystemExit(f"{len(ES)} visualizadores en español y {len(IN)} en inglés")
for e, i in zip(ES, IN):
    a, b = json.loads((RAIZ / e).read_text(encoding="utf-8")), json.loads((EN / "_obra" / i).read_text(encoding="utf-8"))
    if e[12:14] != i[12:14] or a.keys() != b.keys() or len(a["pasos"]) != len(b["pasos"]):
        mal.append(f"{i}: no es la pareja de {e}")
        continue
    if a["codigo"] != b["codigo"] and not a.get("crudo"):                # los de AnTT cambian de nombres: los mira construye.py
        mal.append(f"{i}: otro programa")
    for k in ("titulo", "etiqueta", "idea", "entrada"):
        if cifras(a.get(k)) != cifras(b.get(k)):
            mal.append(f"{i}, {k}: otras cifras")
    for j, (p, q) in enumerate(zip(a["pasos"], b["pasos"]), 1):
        n += 1
        if p.keys() != q.keys() or any(p.get(k) != q.get(k) for k in ("linea", "lineaFin")):
            mal.append(f"{i}, paso {j}: otra línea u otros campos")
        for k in p:
            if k != "codigo" and cifras(p[k]) != cifras(q[k]):
                mal.append(f"{i}, paso {j}, {k}: {cifras(p[k])} → {cifras(q[k])}")
        for k in ("memoria", "hechos", "metas"):
            if len(p.get(k) or []) != len(q.get(k) or []):
                mal.append(f"{i}, paso {j}: otro número de {k}")
        if [m["e"] for m in p.get("metas", [])] != [m["e"] for m in q.get("metas", [])]:
            mal.append(f"{i}, paso {j}: otras metas cerradas")
print("\n".join(mal))
print(f"{len(ES)} visualizadores, {n} pasos")
raise SystemExit(f"{len(mal)} diferencias" if mal else 0)

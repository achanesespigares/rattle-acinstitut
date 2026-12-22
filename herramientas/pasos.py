#!/usr/bin/env python3
"""Escribe los pasos de los visualizadores en datos/pasos/.

«Lo que corre» sale de simular aquí el programa con la entrada de cada visualizador.
«Lo que se demuestra» sigue las reglas de la guía oficial (docs/GUIDE.md y docs/REFERENCE.md):
no es la salida del compilador. Los pasos con "crudo" sí son salida real de AnTT (herramientas/trazar.py).
"""
import json, pathlib
RAIZ = pathlib.Path(__file__).resolve().parent.parent
SAL = RAIZ / "datos" / "pasos"; SAL.mkdir(parents=True, exist_ok=True)

def P(linea, nota, memoria=None, hechos=(), metas=(), fin=None, **k):
    d = dict(linea=linea, nota=nota, hechos=list(hechos), metas=list(metas), **k)
    if fin: d["lineaFin"] = fin
    if memoria is not None: d["memoria"] = [[a, str(b)] for a, b in memoria]
    return d
def M(n, t, e="", por=""): return dict(n=n, t=t, e=e, por=por)
def guarda(nombre, titulo, etiqueta, idea, codigo, pasos, entrada=None, **k):
    n = codigo.strip("\n").count("\n") + 1
    assert all(p["linea"] <= n for p in pasos), nombre
    d = dict(titulo=titulo, etiqueta=etiqueta, idea=idea, codigo=codigo.strip("\n") + "\n", pasos=pasos, **k)
    if entrada: d["entrada"] = entrada
    (SAL / f"{nombre}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), "utf-8")
    print(nombre, len(pasos))

# ── 00 ────────────────────────────────────────────────────────────────
n = 21
guarda("00-como-leer-1", "El doble de un número", "requires · ensures",
 "Un `u8` va de 0 a 255. El contrato pide que `n` sea menor que 128 y promete el doble.", """
#[total]
pub fn double(n: u8) -> u8
    requires { n < 128 }
    ensures { result ≡ 2 * n }
{
    n + n
}
""", [
 P(2, "Entramos con `n = 21`. El demostrador no mira el 21: trabaja con un `n` cualquiera, del que solo sabe que es un `u8`.", [("n", n)], ["n < 256"]),
 P(3, "`requires` es una hipótesis. Quien llame a `double` tendrá que demostrarla; aquí dentro se da por sabida.", None, ["n < 256", "n < 128"]),
 P(4, "`ensures` es la promesa. Queda apuntada como meta hasta que haya un resultado.", None, ["n < 256", "n < 128"], [M("la promesa", "result ≡ 2 * n")]),
 P(6, "La suma se ejecuta sin comprobar nada. A cambio, hay que demostrar que cabe en un `u8`: sale de `n < 128`.", [("n", n), ("n + n", n + n)], ["n < 256", "n < 128"], [M("la suma cabe", "n + n < 256", "ok", "de n < 128"), M("la promesa", "result ≡ 2 * n")]),
 P(7, "El resultado es `n + n`, que es `2 * n`. No queda ninguna meta: vale para los 128 valores permitidos, no solo para el 21.", [("n", n), ("result", n + n)], ["n < 256", "n < 128", "result ≡ n + n"], [M("la promesa", "n + n ≡ 2 * n", "ok", "aritmética")]),
], "n = 21")

# ── 04 ────────────────────────────────────────────────────────────────
x, y = 3, 7
guarda("04-contratos-1", "El mayor de dos", "ensures · if",
 "Con una entrada concreta el programa pasa por una sola rama. La demostración tiene que pasar por las dos.", """
#[total]
pub fn max(x: u8, y: u8) -> u8
    ensures { result ≡ specs.larger x y }
{
    if x < y { y } else { x }
}
""", [
 P(2, "Entran 3 y 7. Para el demostrador, dos `u8` cualesquiera.", [("x", x), ("y", y)], ["x < 256", "y < 256"]),
 P(3, "La promesa usa `larger`, una función escrita aparte, en `specs/`. Es matemática: no se ejecuta.", None, ["x < 256", "y < 256"], [M("returns", "result ≡ larger x y")]),
 P(5, "3 < 7 es cierto, así que el programa toma la primera rama. El demostrador no sabe cuál toca: parte la meta en dos casos.", [("x", x), ("y", y), ("x < y", "true")], ["x < 256", "y < 256"], [M("caso x < y", "y ≡ larger x y"), M("caso y ≤ x", "x ≡ larger x y")]),
 P(5, "Si `x < y`, `larger x y` vale `y` por definición. Primer caso cerrado.", [("x", x), ("y", y), ("result", max(x, y))], ["x < 256", "y < 256", "larger x y = cond (ltb x y) y x"], [M("caso x < y", "y ≡ larger x y", "ok", "grind_qf"), M("caso y ≤ x", "x ≡ larger x y")]),
 P(5, "Esta rama no se ha ejecutado con 3 y 7, pero también hay que demostrarla. Si `y ≤ x`, `larger x y` vale `x`.", [("x", x), ("y", y), ("result", max(x, y))], ["x < 256", "y < 256", "larger x y = cond (ltb x y) y x"], [M("caso x < y", "y ≡ larger x y", "ok", "grind_qf"), M("caso y ≤ x", "x ≡ larger x y", "ok", "grind_qf")]),
], "x = 3, y = 7")

# ── 05 ────────────────────────────────────────────────────────────────
lo, hi = 100, 200
base = ["low < 256", "high < 256", "low < high"]
guarda("05-operadores-1", "El punto medio que desborda", "u8 · suma",
 "Es el fallo clásico de la búsqueda binaria. Con números pequeños no se ve nunca.", """
#[total]
pub fn middle(low: u8, high: u8) -> u8
    requires { low < high }
{
    (low + high) / 2
}
""", [
 P(3, "La única condición es que `low` sea menor que `high`.", None, base),
 P(5, "100 + 200 = 300, y un `u8` llega a 255. En Rattle la suma no lleva comprobación: por eso exige una demostración, y esta no existe.", [("low", lo), ("high", hi), ("low + high", "300 no cabe")], base, [M("la suma cabe", "low + high < 256", "mal", "falsa con low = 100, high = 200")], pregunta="¿Cuánto vale `low + high` con 100 y 200? ¿Cabe en un `u8`?"),
 P(5, "La división no da problemas: el divisor es 2. Pero con una meta abierta no hay ejecutable: el fallo se descubre antes de correr el programa ni una vez.", [("low", lo), ("high", hi)], base, [M("la suma cabe", "low + high < 256", "mal", "sin demostrar"), M("no se divide entre cero", "2 ≢ 0", "ok", "2 es un literal")]),
], "low = 100, high = 200")
mitad = (hi - lo) // 2
guarda("05-operadores-2", "El punto medio que no desborda", "resta · división · suma",
 "La misma cuenta, ordenada de otra forma. Ahora cada operación tiene de dónde sacar su demostración.", """
#[total]
pub fn middle(low: u8, high: u8) -> u8
    requires { low < high }
    ensures at_least { low ≤ result }
    ensures below_end { result < high }
{
    let half = (high - low) / 2;
    low + half
}
""", [
 P(3, "La misma condición que antes.", None, base),
 P(4, "Dos promesas, cada una con su nombre: el resultado no baja de `low` y no llega a `high`.", None, base, [M("at_least", "low ≤ result"), M("below_end", "result < high")], fin=5),
 P(7, "La resta exige no bajar de cero. Sale directamente de `low < high`.", [("low", lo), ("high", hi), ("high - low", hi - lo), ("half", mitad)], base + ["half ≡ (high - low) / 2"], [M("la resta no baja de cero", "low ≤ high", "ok", "de low < high"), M("at_least", "low ≤ result"), M("below_end", "result < high")]),
 P(8, "`low + half` no pasa de `high`, y `high` es un `u8`. La suma cabe.", [("low", lo), ("high", hi), ("half", mitad), ("result", lo + mitad)], base + ["half ≡ (high - low) / 2", "result ≡ low + half"], [M("la suma cabe", "low + half < 256", "ok", "omega"), M("at_least", "low ≤ low + half", "ok", "omega"), M("below_end", "low + half < high", "ok", "omega")]),
], "low = 100, high = 200")

# ── 07 ────────────────────────────────────────────────────────────────
guarda("07-referencias-1", "Antes y después de un préstamo", "&mut · .old · .new",
 "Quien llama no ve el cuerpo de `add_one`. Solo ve su contrato, y con eso le basta.", """
#[total]
pub fn add_one(n: &mut u8)
    requires { n.old < 255 }
    ensures { n.new ≡ n.old + 1 }
{
    *n += 1;
}

#[total]
pub fn eight() -> u8
    ensures { result ≡ 8 }
{
    let mut a = 6;
    add_one(&mut a);
    add_one(&mut a);
    a
}
""", [
 P(11, "Queremos demostrar que `eight` devuelve 8.", None, [], [M("returns", "result ≡ 8")]),
 P(13, "`a` empieza en 6.", [("a", 6)], ["a ≡ 6"], [M("returns", "result ≡ 8")]),
 P(14, "Al llamar hay que demostrar el `requires` con los valores de aquí: `n.old` es 6.", [("a", 6), ("n apunta a", "a")], ["a ≡ 6"], [M("requires de add_one", "6 < 255", "ok", "aritmética"), M("returns", "result ≡ 8")]),
 P(14, "Al volver, el préstamo termina y el `ensures` se convierte en un hecho. `a` toma el valor de `n.new`.", [("a", 7)], ["a ≡ 6 + 1"], [M("returns", "result ≡ 8")]),
 P(15, "Segunda llamada, mismo contrato, otro valor de partida.", [("a", 8)], ["a ≡ 7 + 1"], [M("requires de add_one", "7 < 255", "ok", "aritmética"), M("returns", "result ≡ 8")]),
 P(16, "Se devuelve `a`. La promesa sale de los dos `ensures` encadenados.", [("a", 8), ("result", 8)], ["a ≡ 7 + 1", "result ≡ a"], [M("returns", "7 + 1 ≡ 8", "ok", "aritmética")]),
], "a = 6")

# ── 09 ────────────────────────────────────────────────────────────────
datos, limite = [3, 8, 5, 9], 5
above = lambda l, xs: sum(1 for v in xs if v > l)
lista = lambda xs: "[" + ", ".join(map(str, xs)) + "]"
cod9 = """
#[total]
fn count_above(readings: &[u32], limit: u32) -> usize
    ensures { result ≡ specs.above limit readings.now }
{
    let mut count = 0;
    for &x in readings {
        if x > limit {
            count += 1;
        }
    }
    count
}
"""
inv = ["count + above limit queda ≡ above limit readings", "count + length queda ≤ length readings"]
cuenta = lambda c, q: f"{c} + {above(limite, q)} = {above(limite, datos)}"
pasos = [
 P(3, "Hay que contar cuántas lecturas pasan de `limit`. `above` es la definición matemática de ese recuento.", None, [], [M("returns", "result ≡ above limit readings")]),
 P(5, "`count` empieza en 0 y queda toda la lista. El invariante vale al entrar: 0 más lo que falta es el total.", [("count", 0), ("queda", lista(datos)), ("comprobación", cuenta(0, datos))], [], [M("vale al entrar", "0 + above limit readings ≡ above limit readings", "ok", "grind"), M("returns", "result ≡ above limit readings")]),
]
c = 0
for i, v in enumerate(datos):
    resto = datos[i + 1:]
    si = v > limite
    if si: c += 1
    nota = (f"`x = {v}` pasa de {limite}: `count` sube a {c}." if si else f"`x = {v}` no pasa de {limite}: `count` se queda en {c}.")
    extra = {0: " El demostrador no recorre la lista. Supone el invariante al empezar una vuelta cualquiera y demuestra que sigue valiendo al acabarla.",
             1: " Lo contado sube en 1 y lo que falta por contar baja en 1: la suma no cambia.",
             2: " Mira la comprobación: la suma sigue dando 2.", 3: " Ya no queda nada."}[i]
    metas = [M("se conserva, rama sí", "count + 1 + above limit resto ≡ above limit readings", "ok", "grind"), M("se conserva, rama no", "count + above limit resto ≡ above limit readings", "ok", "grind")]
    if i == 1: metas.insert(0, M("count + 1 cabe en un usize", "count + 1 ≤ length readings", "ok", "omega"))
    pasos.append(P(8 if si else 7, nota + extra, [("x", v), ("count", c), ("queda", lista(resto)), ("comprobación", cuenta(c, resto))], inv, metas + [M("returns", "result ≡ above limit readings")]))
pasos.append(P(11, "Al salir no queda nada, y `above limit [] = 0`. El invariante se ha convertido en la promesa.", [("count", c), ("result", c)], inv + ["queda ≡ []"], [M("returns", "count ≡ above limit readings", "ok", "del invariante")]))
assert c == 2
guarda("09-bucles-1", "Contar los que pasan de un límite", "for · invariante",
 "El invariante dice algo que es cierto en todas las vueltas: lo contado más lo que falta por contar es el total.", cod9, pasos, f"readings = {lista(datos)}, limit = {limite}")

# ── 11 ────────────────────────────────────────────────────────────────
guarda("11-invariantes-1", "Un número que siempre es par", "ghost · Model",
 "El campo `ghost` no ocupa memoria. Obliga a quien construye un `Even`, y ayuda a quien lo recibe.", """
#[derive(Drop)]
pub struct Even {
    n: u8,
    ghost even: { n % 2 ≡ 0 },
}

impl Even {
    #[total]
    pub fn next(&mut self)
        requires { self.old < 254 }
        ensures { self.new ≡ self.old + 2 }
    {
        self.n += 2;
    }
}
""", [
 P(4, "El invariante: `n` es par. En memoria solo está `n`.", [("self.n", 6)], [], sinmemoria=""),
 P(9, "Recibimos un `Even` cualquiera. Que es par no hay que comprobarlo: viene con el tipo.", [("self.n", 6)], ["n < 256", "n % 2 ≡ 0"]),
 P(10, "El contrato habla de `self.old` como de un número, sin nombrar el campo: eso es lo que da el modelo.", None, ["n < 256", "n % 2 ≡ 0", "n < 254"], [M("returns", "self.new ≡ self.old + 2")], fin=11),
 P(13, "Se cambia el campo. La suma cabe, porque `n` es menor que 254.", [("self.n", 8)], ["n < 256", "n % 2 ≡ 0", "n < 254"], [M("la suma cabe", "n + 2 < 256", "ok", "de n < 254"), M("returns", "self.new ≡ self.old + 2")]),
 P(14, "Al devolver el préstamo, el valor vuelve a ser un `Even` y el invariante se exige de nuevo: si `n` es par, `n + 2` también.", [("self.n", 8)], ["n < 256", "n % 2 ≡ 0", "n < 254"], [M("invariante even", "(n + 2) % 2 ≡ 0", "ok", "omega"), M("returns", "n + 2 ≡ n + 2", "ok", "refl")]),
], "self.n = 6")

# ── 13 ────────────────────────────────────────────────────────────────
guarda("13-hilos-es-1", "Una escritura que se queda corta", "always io · bucle",
 "`write` puede escribir solo una parte de lo que se le da. El contrato habla del historial de llamadas al sistema.", """
fn write_all(mut bytes: &[u8]) -> Result<(), Errno>
    requires io { specs.Behind io.old bytes.now × (length bytes.now ≤ 4096) }
    always io { specs.Own specs.Copying io.log }
    ensures io { elim result [ Ok _ ↦ specs.Behind io.new [] | Err _ ↦ specs.HasFailed io.new ] }
{
    while bytes.len() > 0 {
        let written = io::write(OUTPUT, bytes)?;
        bytes = bytes.split_at(written).1;
    }
    Ok(())
}
""", [
 P(2, "`Behind historial pendiente`: se ha escrito todo lo leído menos `pendiente`. Al entrar, lo pendiente es todo `bytes`.", None, ["Behind io.old bytes"]),
 P(3, "`always io` se exige después de **cada** llamada al sistema, no solo al final: la salida nunca se adelanta ni pierde el orden.", None, ["Behind io.old bytes"], [M("always io", "Copying io.log, tras cada llamada")]),
 P(7, "Se pide escribir `hola` y el sistema solo acepta 3 bytes. No es un error: `write` devuelve 3.", [("bytes", "hola"), ("written", 3), ("salida", "hol")], ["Behind io.now (lo que queda)", "written ≤ length bytes"], [M("always io", "Copying io.log", "ok", "la salida es un prefijo de la entrada")]),
 P(8, "Se descartan los 3 escritos. Lo pendiente es `a`, y el invariante se conserva.", [("bytes", "a"), ("salida", "hol")], ["Behind io.now bytes"], [M("se conserva", "Behind io.now bytes", "ok", "std, lemas de IO")]),
 P(7, "Segunda vuelta: el sistema acepta el que faltaba.", [("bytes", "a"), ("written", 1), ("salida", "hola")], ["Behind io.now (lo que queda)", "written ≤ length bytes"], [M("always io", "Copying io.log", "ok", "la salida es un prefijo de la entrada")]),
 P(10, "No queda nada pendiente: `Behind io.new []`. Un programa que ignorara el 3 del primer `write` no pasaría la demostración.", [("bytes", "(vacío)"), ("salida", "hola")], ["Behind io.now []"], [M("ensures io", "Behind io.new []", "ok", "del invariante")]),
], "bytes = hola")

# ── 16 ────────────────────────────────────────────────────────────────
items, key = [2, 5, 8, 12, 16, 23, 38], 23
cod16 = """
#[total]
pub fn search(items: &[u32], key: u32) -> Option<usize>
    requires { specs.IsSorted items.now }
    ensures hit { (i : ℕ) → result ≡ Some i → item_at items.now i ≡ Some key }
    ensures miss { result ≡ None → (i : ℕ) → item_at items.now i ≢ Some key }
{
    let mut low = 0;
    let mut high = items.len();
    while low < high {
        let mid = low + (high - low) / 2;
        if items[mid] == key {
            return Some(mid);
        }
        if items[mid] < key {
            low = mid + 1;
        } else {
            high = mid;
        }
    }
    None
}
"""
fuera = ["la clave no está antes de low", "la clave no está desde high en adelante", "high ≤ length items"]
lo, hi = 0, len(items)
pasos = [P(3, "La lista tiene que estar ordenada. Sin eso, descartar una mitad no tendría sentido.", None, ["items está ordenada"]),
 P(8, "Al empezar no se ha descartado nada: el tramo es la lista entera.", [("low", lo), ("high", hi), ("tramo", lista(items))], ["items está ordenada"] + fuera, [M("vale al entrar", "no hay nada antes de 0 ni desde length items", "ok", "at_start")])]
vuelta = 0
while lo < hi:
    mid = lo + (hi - lo) // 2; vuelta += 1
    mem = [("low", lo), ("high", hi), ("mid", mid), ("items[mid]", items[mid])]
    if vuelta == 1:
        pasos.append(P(10, "El punto medio del capítulo 5: no desborda y cae dentro del tramo.", mem, ["items está ordenada"] + fuera + ["low < high"], [M("la suma cabe", "low + (high - low) / 2 < high", "ok", "omega"), M("mid está dentro", "mid < length items", "ok", "omega")]))
    if items[mid] == key:
        pasos.append(P(12, f"`items[{mid}]` es {key}. Encontrada, y la promesa `hit` es justo lo que acaba de comprobar el `if`.", mem + [("result", f"Some({mid})")], ["items está ordenada"] + fuera + ["items[mid] ≡ key"], [M("hit", "item_at items mid ≡ Some key", "ok", "del if")]))
        break
    if items[mid] < key:
        pasos.append(P(15, f"{items[mid]} es menor que {key}. Como la lista está ordenada, todo lo que hay hasta `mid` también lo es: se descarta.", [("low", mid + 1), ("high", hi), ("tramo", lista(items[mid + 1:hi]))], ["items está ordenada"] + fuera, [M("se conserva", "la clave no está antes de mid + 1", "ok", "drop_left"), M("el tramo se acorta", "high - (mid + 1) < high - low", "ok", "omega")])); lo = mid + 1
    else:
        pasos.append(P(17, f"{items[mid]} no es menor que {key}, ni igual. Se descarta desde `mid`.", [("low", lo), ("high", mid), ("tramo", lista(items[lo:mid]))], ["items está ordenada"] + fuera, [M("se conserva", "la clave no está desde mid", "ok", "drop_right"), M("el tramo se acorta", "mid - low < high - low", "ok", "omega")])); hi = mid
pasos.append(P(20, "Con 23 no se llega aquí, pero hay que demostrarlo igual. Si el tramo se vacía, no queda sitio donde pueda estar la clave.", [("result", f"Some({mid})")], ["items está ordenada"] + fuera + ["high ≤ low"], [M("miss", "la clave no está en items", "ok", "not_there")]))
assert items[mid] == key
guarda("15-proyecto-1", "La búsqueda binaria", "while · dos promesas",
 "En lo que corre, un tramo que se encoge. En lo que se demuestra, la razón por la que se puede encoger.", cod16, pasos, f"items = {lista(items)}, key = {key}")

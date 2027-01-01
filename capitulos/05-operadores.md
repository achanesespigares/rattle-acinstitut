---
title: Operadores que piden una demostración
subtitle: Sumar, dividir, indexar y convertir, sin red y sin caída
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

En la pizarra, antes de dividir entre *x* se escribe «si *x* ≠ 0». Antes de sacar la raíz de *y*, «si *y* ≥ 0». Son condiciones que se comprueban una vez, con la cabeza, y ya no se vuelven a mirar.

En los lenguajes de programación, esa condición se comprueba **cada vez** que se ejecuta la operación, o no se comprueba.

## La pregunta

¿Qué operaciones tienen una condición escondida? ¿Y se puede demostrar una sola vez, como en la pizarra?

## La idea

En Rattle, cada operación con condición crea una **meta**. No hay comprobación al ejecutar: hay una demostración al compilar.

| Escribes | Demuestras |
|---|---|
| `a + b`, `a - b`, `a * b`, `-a` | que el resultado cabe en su tipo |
| `a / b`, `a % b` | que `b` no es cero y que el cociente cabe |
| `a << n`, `a >> n` | que `n` no es negativo y es menor que el número de bits |
| `a[i]` | que `i` está dentro |
| `&a[i..j]` | que el tramo está dentro |
| `n as u8` | que el número cabe |
| operaciones con `f32` y `f64` | que el resultado no es NaN |

## Construcción

### 1 · El fallo que no se ve

Es la función del capítulo 1, ahora en Rattle:

:::{tip} Predice
¿Qué meta quedará abierta? ¿Con qué valores es falsa?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/05-operadores-1.json"}
```

La meta es **falsa**, y eso es una buena noticia: no falta habilidad para demostrarla, sobra un fallo en el programa. Este mismo error estuvo [unos nueve años](https://research.google/blog/extra-extra-read-all-about-it-nearly-all-binary-searches-and-mergesorts-are-broken/) en la búsqueda binaria de la biblioteca de Java. Solo aparecía con listas de unos mil millones de elementos.

### 2 · El mismo cálculo, con otro orden

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/05-operadores-2.json"}
```

- La **resta** `high - low` pide que `low ≤ high`. Sale del `requires`.
- La **división** entre 2 no pide nada: el divisor es un número distinto de cero escrito en el código.
- La **suma** `low + half` pide que quepa. Como no pasa de `high`, que ya es un `u8`, cabe.

La parte matemática de esa suma, y de la promesa `below_end`, se puede comprobar aparte, en AnTT:

```antt
pub medio : (low high : ℕ) → low < high → low + (high - low) / 2 < high
medio low high h = omega
```

`omega` resuelve sumas, restas y comparaciones de números naturales, y también divisiones entre un número fijo.

### 3 · Tres formas de cerrar una meta

Cuando una operación no se puede demostrar, hay tres salidas. Con `a + b` para dos `u8` cualesquiera:

**Pedirlo.** Que lo demuestre quien llama.

```rust
#[total]
pub fn add(a: u8, b: u8) -> u8
    requires { a + b < 256 }
    ensures { result ≡ a + b }
{
    a + b
}
```

**Comprobarlo.** Con un `if`, y entonces se sabe en la rama.

```rust
if b <= 255 - a { a + b } else { 255 }
```

**Cambiar de operación.** Si de verdad quieres que dé la vuelta, dilo.

```rust
a.wrapping_add(b)
```

:::{important} La pregunta que hace el compilador
Cada meta abierta es una pregunta: ¿por qué cabe? ¿Por qué está dentro? Si tienes la respuesta, escríbela. Si no la tienes, puede que hayas encontrado un fallo.
:::

### 4 · `prove!`, un hecho a mitad de camino

A veces la razón está clara, pero hay que decirla. `prove!` añade una meta en ese punto y, a partir de ahí, un hecho:

```rust
let (left, right) = (a / 2, b / 2);
prove! { left + right < 256 };
left + right
```

*De la guía oficial, sección «Proofs».*

`prove!` no se ejecuta ni forma parte del contrato. Es el «observemos que…» de una demostración en la pizarra. En AnTT, ese hecho es:

```antt
pub mitades : (a b : ℕ) → a < 256 → b < 256 → a / 2 + b / 2 < 256
mitades a b pa pb = omega
```

::::{div}
:class: afondo
### 5 · Los decimales

Con `f64`, la condición es que el resultado no sea **NaN**, el valor que aparece al hacer 0/0 o ∞ − ∞. Es una meta más incómoda, porque un `f64` que llega como argumento podría ser ya un NaN, y la táctica automática no sabe de decimales.

Si quieres aceptar los NaN, hay un tipo para eso: `MaybeNan<f64>`. Y conviene saber que solo los operadores y `f64::sqrt` llevan esa condición. Métodos como `mul_add` o `hypot` pueden dar un NaN también en un programa verificado.

El repositorio tiene un ejemplo muy de clase, [`tests/programs/quadratic`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/quadratic/roots/src/lib.rt), que calcula una raíz de *ax*² + *bx* + *c*. Para que nada se desmande exige que los coeficientes sean moderados y que *a* no sea cero, y promete el valor de la fórmula **redondeando en cada paso**. No promete la raíz exacta: para *a* = 1, *b* = 10⁹ y *c* = 1, el resultado es 0.
::::

## Conexiones

- La búsqueda binaria usa este punto medio, y es el proyecto del capítulo 15.
- En el libro de Python, los enteros no desbordan: crecen. En R y en Julia, sí tienen tamaño fijo. En Rattle se elige el tamaño y se demuestra que alcanza.

## La grieta

En los contratos hemos usado `≤`, `+` y poco más. Para prometer que una función cuenta, ordena o busca, hace falta un vocabulario más rico. Lo escribes tú: [Escribir especificaciones](06-especificaciones.md).

## Ejercicios

1. **La condición.** ¿Qué hay que demostrar en `total / n`? ¿Y en `lista[i + 1]`? (Cuidado: en esta son dos cosas.)
2. **Cuánto pedir.** Escribe el `requires` más débil que permite calcular `a * 10` con `a: u8`.
3. **Con un `if`.** Escribe, sin `requires`, una función `capped_sum(a: u8, b: u8) -> u8` que devuelva `a + b` si cabe y 255 si no.
4. **La conversión.** `let n: u32 = 300; n as u8`. ¿Qué hace Rust? ¿Y Rattle?

## Solucionario

1. En `total / n`, que `n` no es cero (y, con números con signo, que el cociente cabe). En `lista[i + 1]`, que `i + 1` cabe en un `usize` **y** que `i + 1` es menor que la longitud.
2. `requires { a < 26 }`: 25 · 10 = 250 cabe, y 26 · 10 = 260 no.
3. ```rattle
   #[total]
   pub fn capped_sum(a: u8, b: u8) -> u8 {
       if b <= 255 - a { a + b } else { 255 }
   }
   ```
   `255 - a` no baja de cero porque `a` es un `u8`. Escribir `if a + b <= 255` no serviría: la suma ya pide su demostración en la propia condición.
4. Rust recorta y da 44, sin avisar. Rattle pide demostrar que 300 < 256, que es falso: no compila.

---
title: "Proyecto: la búsqueda binaria"
subtitle: Un crate entero, del enunciado a la demostración
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Buscas una palabra en un diccionario de papel. Abres por la mitad, miras si te has pasado y repites con la mitad que toca. Con un millón de páginas bastarían veinte aperturas.

En los años ochenta, Jon Bentley ponía este problema en sus cursos para programadores profesionales. Cuenta en *Programming Pearls* que, con un par de horas por delante, solo uno de cada diez lo escribía bien. Hay cuatro sitios donde equivocarse: el punto medio, el `<` o `<=`, el `mid + 1` y qué pasa si no está.

Y la historia tiene un segundo acto. El propio Bentley **demostró** en el libro que su versión era correcta, y tenía el fallo del punto medio. Su demostración usaba enteros sin límite, y los del ordenador lo tienen. Joshua Bloch, que había llevado ese mismo fallo a la biblioteca de Java, [lo contó veinte años después](https://research.google/blog/extra-extra-read-all-about-it-nearly-all-binary-searches-and-mergesorts-are-broken/).

## La pregunta

¿Podemos escribirla de manera que esos cuatro errores sean **imposibles**?

## La idea

Seguir siempre el mismo orden: primero qué es correcto, luego el programa, después el invariante y al final la demostración.

## Construcción

### 1 · Qué es correcto

Hacen falta dos definiciones, en `specs/Lib.antt`. La primera, qué es una lista ordenada:

```antt
abbrev pub IsSorted : List ℕ → Type 0
IsSorted xs = (i j a b : ℕ) → i ≤ j → get_elem? xs i ≡ some a → get_elem? xs j ≡ some b → a ≤ b
```

Se lee: si `i` no está después de `j`, el elemento de `i` no es mayor que el de `j`. `get_elem? xs i` da `some` del elemento, o `none` si la posición no existe.

La segunda es la frase clave del diccionario: **fuera del tramo que me queda, no está**.

```antt
abbrev pub Outside : (xs : List ℕ) (key low high : ℕ) → Type 0
Outside xs key low high =
    ((j : ℕ) → j < low → get_elem? xs j ≢ some key)
    × ((j : ℕ) → high ≤ j → get_elem? xs j ≢ some key)
```

### 2 · El programa y su contrato

`src/lib.rt`:

```rust
#![targets("x86_64-linux")]

ghost { from native.List use get_elem? as item_at };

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
```

- La primera línea dice que solo se compila para Linux de 64 bits. Sin ella, cada meta tendría que valer también para un `usize` de 32.
- `hit` y `miss` son las **dos mitades** de la promesa. El ejercicio 2 del capítulo 14 enseña qué pasa si falta una.

:::{tip} Predice
Buscando 23 en `[2, 5, 8, 12, 16, 23, 38]`, ¿cuántas vueltas da el bucle?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/15-proyecto-1.json"}
```

### 3 · El invariante y la medida

`proofs/Invariants.antt`, sin los `use` de la cabecera:

```antt
abbrev pub search {𝓁} : search-given {𝓁, _}
search = record {
  loop-low = λ now. Outside now.items.now now.key now.low now.high × (now.high ≤ length now.items.now);
  loop-low-measure = λ now. now.high - now.low;
}
```

- El bucle se llama `low` porque es la primera variable de su condición.
- La segunda parte, `high ≤ length`, parece un detalle. Sin ella, no se puede demostrar que `items[mid]` está dentro.

### 4 · Los lemas

Las dos ramas que acortan el tramo tienen su lema, y la entrada y la salida también. **Al empezar** no se ha descartado nada:

```antt
pub at_start : (xs : List ℕ) (key : ℕ) → Outside xs key 0 (length xs)
at_start xs key = (λ j before. absurd omega, λ j after. grind (get_elem?-eq-none, after))
```

**Si el del medio es menor que la clave**, se descarta todo hasta él, incluido:

```antt
pub drop_left : (xs : List ℕ) (key low high mid m : ℕ)
    → IsSorted xs → get_elem? xs mid ≡ some m → m < key
    → Outside xs key low high → Outside xs key (mid + 1) high
drop_left xs key low high mid m sorted is_m small out =
    (λ j before found. omega (sorted j mid key m omega found is_m), out.1)
```

La demostración es la que harías hablando. Supón que la clave está en una posición `j` antes de `mid + 1`. Como la lista está ordenada, la clave no es mayor que `m`. Pero `m < key`. Contradicción.

**Si es mayor**, lo mismo por el otro lado, con `drop_right`. Y **al acabar**, con el tramo vacío, no queda sitio:

```antt
pub not_there : (xs : List ℕ) (key low high : ℕ)
    → Outside xs key low high → high ≤ low → (j : ℕ) → get_elem? xs j ≢ some key
not_there xs key low high out empty j = grind (out.0 j, out.1 j)
```

Falta que el tramo **se acorte** en las dos ramas, que es la medida. Los dos casos salen con `omega`. Este es el que acompaña a `drop_left`:

```antt
pub shorter_left : (low high : ℕ) → low < high → high - (low + (high - low) / 2 + 1) < high - low
shorter_left low high h = omega
```

### 5 · Los cuatro errores, uno a uno

| Error | Qué meta no sale |
|---|---|
| `mid = (low + high) / 2` | Que la suma cabe, si los índices son de 32 bits, como en Java, y la lista es enorme. Aquí cabe siempre: ninguna lista es tan larga como para que desborde. |
| `while low <= high` | `items[mid]` puede quedar fuera, con la lista vacía por ejemplo. |
| `low = mid` en lugar de `mid + 1` | La medida: con `high = low + 1`, `mid` es `low` y el tramo no se acorta. |
| devolver `Some(low)` si no está | `hit`: ese elemento no es la clave. |

:::{important} Lo que se ha comprobado aquí
Los lemas de este capítulo han pasado por AnTT. El programa, en su versión de Rust, encuentra los siete elementos del ejemplo y no encuentra otros cuatro valores que no están. El crate completo **no se ha compilado con `rattle`**: es posible que falte algún ajuste al unir las piezas. El capítulo 17 lo detalla.
:::

::::{div}
:class: afondo
### 6 · Unir los lemas con el programa

Los lemas van en `proofs/Lib.antt` y se añaden a la táctica por defecto. Lo que ella no cierre se contesta por su nombre. Para `miss`, por ejemplo, el compilador generaría una meta cuyo nombre acaba en `clause-miss`, y la respuesta usaría `not_there` con el invariante a la salida del bucle, `known.loop-low.invariant`.

La forma de trabajar es la del capítulo 2: `.dev`, leer la primera meta abierta, copiar los nombres que imprime y repetir. Los nombres **no se adivinan**: se copian.

### 7 · La de la biblioteca

La biblioteca de Rattle trae su `binary_search`, para cualquier tipo con orden. Su contrato separa dos promesas: que el índice está dentro, siempre, y que encuentra lo que debe, **si** la lista está ordenada.

```rust
pub fn binary_search(self, item: &T) -> Result<usize, usize>
where
    T: Ord,
    ensures in_bounds {
        elim result [ Ok index ↦ index < length self.now | Err index ↦ index ≤ length self.now ]
    }
    ensures finds {
        specs.cmp.IsSorted T-Ord.cmp self.now
        → specs.search.Finds (λ x. T-Ord.cmp x item.now) self.now result
    }
```

*Del repositorio oficial: [`library/core/src/slice/search.rt`](https://github.com/anthropics/rattle/blob/main/rattle/library/core/src/slice/search.rt).*

Es una decisión de diseño distinta de la nuestra: no tiene `requires`, así que se puede llamar con una lista desordenada. No pasa nada malo, pero tampoco se promete que encuentre nada.
::::

## Conexiones

- El punto medio es el del **capítulo 5**; las dos promesas, las del **4**; el invariante y la medida, los del **9**; el hábito de romperlo a propósito, el del **14**.
- En cálculo, el **método de la bisección** es este mismo programa con números reales: el invariante es que el signo cambia en el tramo, y el teorema de Bolzano hace el papel de la lista ordenada.

## La grieta

La búsqueda binaria descarta la mitad en cada paso, así que da pocas vueltas. Pero en ningún sitio del contrato pone que sea **rápida**. Se cumpliría igual recorriendo la lista entera. Hoy Rattle no puede prometer cuánto tarda un programa. Sus autores no lo cuentan entre lo que garantiza, y es una buena pregunta para seguir.

## Ejercicios

1. **A mano.** Haz la tabla de `low`, `high` y `mid` al buscar 3 en `[2, 5, 8, 12, 16, 23, 38]`.
2. **Sin orden.** Quita el `requires`. ¿Qué lemas dejan de poder usarse? Da una lista de tres elementos en la que el programa falle.
3. **La primera aparición.** Con repetidos, `search` puede devolver cualquiera. Escribe el `ensures` de una versión que devuelva la primera.
4. **Contar vueltas.** ¿Cuántas vueltas da como mucho con 7 elementos? ¿Y con un millón?

::::{div}
:class: afondo
5. **`drop_right`.** Escribe su enunciado sin mirar el código del libro y explica con palabras su demostración.
::::

## Solucionario

1. | Vuelta | `low` | `high` | `mid` | `items[mid]` | Se queda |
   |---|---|---|---|---|---|
   | 1 | 0 | 7 | 3 | 12 | la izquierda |
   | 2 | 0 | 3 | 1 | 5 | la izquierda |
   | 3 | 0 | 1 | 0 | 2 | la derecha |
   | fin | 1 | 1 | | | tramo vacío: `None` |
2. `drop_left` y `drop_right`, que usan que está ordenada. Con `[5, 1, 2]` y clave 5: el medio es 1, menor que 5, y se descarta la izquierda, donde estaba.
3. Se añade que antes no hay ninguna:
   ```rust
   ensures first { (i : ℕ) → result ≡ Some i → (j : ℕ) → j < i → item_at items.now j ≢ Some key }
   ```
4. Con 7, tres: el tramo pasa de 7 a 3, a 1 y a 0 en el peor caso. Con un millón, veinte, porque 2²⁰ es 1 048 576.

::::{div}
:class: afondo
5. ```antt
   pub drop_right : (xs : List ℕ) (key low high mid m : ℕ)
       → IsSorted xs → get_elem? xs mid ≡ some m → key < m
       → Outside xs key low high → Outside xs key low mid
   drop_right xs key low high mid m sorted is_m large out =
       (out.0, λ j after found. omega (sorted mid j m key after is_m found))
   ```
   Si la clave estuviera en `j`, de `mid` en adelante, no sería menor que `m`, porque la lista está ordenada. Pero `key < m`.
::::

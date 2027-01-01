---
title: "Bucles: invariante y medida"
subtitle: Lo que es verdad en todas las vueltas
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Cuentas los billetes de un fajo de uno en uno. En cualquier momento puedes decir algo que es cierto: «los que llevo contados más los que me quedan en la mano son todos los del fajo». Es verdad al empezar, sigue siendo verdad después de cada billete y, cuando la mano está vacía, dice justo lo que querías saber.

## La pregunta

Un bucle puede dar mil vueltas o ninguna. ¿Cómo se demuestra algo sobre él sin recorrerlas?

## La idea

Con una frase como la del fajo. Se llama **invariante** y se demuestra en tres pasos:

1. **Vale al entrar.**
2. **Se conserva**: si vale al empezar una vuelta, vale al acabarla.
3. **Al salir, da lo que se quería.**

Y para saber que el bucle termina, hace falta un número que baje en cada vuelta: la **medida**.

## Construcción

### 1 · Contar los que pasan de un límite

```rust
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
```

*De la referencia oficial, sección «A loop».*

:::{tip} Predice
Con `[3, 8, 5, 9]` y límite 5, ¿cuánto suman, después de cada vuelta, los contados y los que faltan por contar?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/09-bucles-1.json"}
```

Fíjate en la **comprobación**: la suma da 2 en todas las vueltas. Cambian los sumandos, no el total.

### 2 · Dónde se escribe

El invariante no va en el programa, sino en `proofs/Invariants.antt`:

```antt
abbrev pub count_above {𝓁} : count_above-given {𝓁, _}
count_above = record {
  loop-x = λ now. (now.count + above now.limit now.x-iterator ≡ above now.limit now.readings.now) × (now.count + length now.x-iterator ≤ length now.readings.now);
}
```

- `loop-x` es el bucle de la variable `x`.
- `now` da el valor de cada variable **en ese momento**: `now.count`, `now.limit`.
- `now.x-iterator` es la lista de lo que **queda** por recorrer.
- `×` une las dos partes. La primera da la promesa. La segunda, que `count` no pasa de la longitud, hace falta para que `count += 1` no desborde.

### 3 · Los tres pasos, demostrados

Las metas de este bucle se pueden enunciar en AnTT y comprobar una a una. Con el invariante escrito como una definición:

```antt
abbrev pub Invariante : (limit : ℕ) (readings : List ℕ) (count : ℕ) (queda : List ℕ) → Type 0
Invariante limit readings count queda =
    (count + above limit queda ≡ above limit readings)
    × (count + length queda ≤ length readings)
```

**Al entrar**, con `count = 0` y toda la lista por delante:

```antt
pub al-entrar : (limit : ℕ) (readings : List ℕ) → Invariante limit readings 0 readings
al-entrar limit readings = (grind, omega)
```

**Se conserva**, cuando `x` pasa del límite (la otra rama es una meta aparte y se demuestra igual):

```antt
pub se-conserva-si : (limit : ℕ) (readings : List ℕ) (count x : ℕ) (rest : List ℕ)
    → Invariante limit readings count (x ∷ rest)
    → limit < x
    → Invariante limit readings (count + 1) rest
se-conserva-si limit readings count x rest inv mayor = (grind, omega)
```

**Al salir**, cuando no queda nada:

```antt
pub al-salir : (limit : ℕ) (readings : List ℕ) (count : ℕ)
    → Invariante limit readings count []
    → count ≡ above limit readings
al-salir limit readings count inv = grind
```

En ninguna de las tres aparece una lista concreta. Por eso valen para mil vueltas y para ninguna.

### 4 · Encontrar el invariante

Una receta que funciona con los bucles que recorren una lista:

:::{important} Lo hecho más lo que falta es el total
Escribe el resultado final como una función de la lista entera. El invariante es: **lo acumulado, junto con esa función aplicada a lo que queda, da el resultado final**.
:::

| Programa | Invariante |
|---|---|
| sumar | `sum + total queda ≡ total items` |
| contar | `count + above limit queda ≡ above limit items` |
| filtrar | `kept ++ below limit queda ≡ below limit items` |

### 5 · Terminar

Un `for` sobre una lista termina porque la lista se acaba: no hay que decir nada. Un `while` necesita una medida, un número natural que baja en cada vuelta:

```antt
loop-i-measure = λ now. length now.items - now.i;
```

Si `i` crece y no pasa de la longitud, la diferencia baja. Y un número natural no puede bajar para siempre.

::::{div}
:class: afondo
### 6 · Lo que el bucle olvida

Dentro del bucle y después de él, del pasado solo se conoce **lo que dice el invariante**. Si antes del bucle `len` valía 10 y el bucle cambia `len`, el demostrador ya no sabe nada de `len` salvo lo que hayas escrito.

Por eso los invariantes que fallan suelen ser verdaderos pero **cortos**. Lo que más se olvida:

- los límites entre índices, como `now.low ≤ now.high`;
- que una longitud no ha cambiado;
- el invariante propio de un `struct` que el bucle modifica.

Si la meta `loop-i-preserved` no sale, no pruebes otra táctica todavía. Pregúntate qué sabes tú del principio de la vuelta que no esté escrito.
::::

## Conexiones

- Los tres pasos son una **demostración por inducción** disfrazada: entrar es el caso base, conservarse es el paso inductivo.
- En física, un invariante es una **ley de conservación**: la energía cambia de forma y el total no.
- En el visualizador del libro de Python, un bucle se entiende mirando cómo cambian las variables. Aquí se entiende mirando lo que **no** cambia.

## La grieta

En la tabla ha aparecido `kept ++ below limit queda`. Para demostrar que ese invariante se conserva hay que usar una ley de `++`: que juntar tres listas da lo mismo se agrupen como se agrupen. Esa viene en la biblioteca. Las leyes de **tus** definiciones, las de `specs/`, no las conoce nadie todavía. Las tácticas no las inventan: hay que demostrarlas. [Inducción](10-induccion.md).

## Ejercicios

1. **Completa el invariante.** Un bucle calcula el mayor de una lista en `best`, que empieza en 0. Escribe el invariante con `largest` (capítulo 6) y `max`.
2. **¿Vale o no vale?** Para el bucle de contar, ¿es invariante `count ≤ length readings`? ¿Basta para demostrar la promesa?
3. **La medida.** Un bucle `while low < high` hace en cada vuelta `low = low + 1` o `high = high - 1`. Da una medida.
4. **El que no termina.** ¿Por qué no hay medida para `while n != 1 { if n % 2 == 0 { n = n / 2 } else { n = 3 * n + 1 } }`?

## Solucionario

1. `max best (largest queda) ≡ largest items`. Al entrar, el máximo entre 0 y `largest items` es `largest items`. Al salir, `largest [] = 0` y queda `best`.
2. Esa desigualdad es verdad en todas las vueltas: nunca se cuentan más de los que hay. Pero sola no sirve de invariante, porque no se conserva: si `count` ya fuera igual a la longitud, sumar 1 la rompería. Hay que decir también cuántos quedan, como en la segunda parte de nuestro invariante. Y tampoco basta para demostrar la promesa: un programa que devuelva siempre 0 también cumple la desigualdad.
3. `high - low`. En los dos casos baja en 1.
4. Si `n` empieza en 0, el bucle no termina nunca, porque la mitad de 0 es 0. Y con los demás naturales, nadie sabe si termina siempre: es la conjetura de Collatz. Una medida, un número natural que bajara en cada vuelta, la demostraría. El bucle se puede escribir en el dialecto de Rust, pero no en una función `#[total]`.

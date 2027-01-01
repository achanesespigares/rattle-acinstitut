---
title: Leer una meta
subtitle: Qué se sabe, qué se pide y cómo se contesta
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Un ejercicio de demostrar tiene siempre la misma forma: «sabiendo que…, demuestra que…». Lo primero que se hace en la pizarra es separar las dos partes: a un lado los datos, al otro lo que se pide.

## La pregunta

Cuando el compilador no consigue demostrar algo solo, ¿qué enseña? ¿Y dónde se escribe la respuesta?

## La idea

Enseña justo eso: los datos y lo que se pide. A cada cosa que se pide la llama **meta** (*goal*) y le pone un nombre. Contestar es escribir, en `proofs/`, una definición con ese nombre.

## Construcción

### 1 · Una meta de verdad

Esta es la meta que el compilador genera para una función del compilador verificado que trae el repositorio, abreviada por sus autores:

```
args : { expr : RefValue expr-Expr-Value; }
eval : { result : ℕ; ensures : { value : ⟦word result ≡ twin.eval self.now⟧ … }; range : eval.result < (2 ^ 64); }
…
goal returns : ⟦result ≡ twin.interpret expr.now⟧
```

*Del repositorio oficial: [`examples/exprc`](https://github.com/anthropics/rattle/blob/main/rattle/examples/exprc/README.md).*

- La última línea es **lo que se pide**. Se llama `returns`: que el resultado cumple el `ensures`.
- Las demás son **lo que se sabe**, una por cada paso del programa hasta ese punto. La llamada a `eval` aporta su resultado, su `ensures` y su rango.

Algunos nombres que verás a menudo:

| Meta | Se pide |
|---|---|
| `returns` | que el resultado cumple el `ensures` |
| `overflow_add-sum` | que la suma guardada en `sum` cabe |
| `in_bounds-a` | que el índice usado en `a` está dentro |
| `prove` | lo que escribiste en un `prove!` |
| `loop-i-preserved` | que el invariante del bucle de `i` se conserva (capítulo 9) |

### 2 · Contestar a mano

La meta de `max` se puede enunciar aparte, en AnTT, y ver qué contesta el demostrador a cada intento:

:::{tip} Predice
El programa tiene un `if`. ¿Cuántas metas habrá al separar los casos?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/08-metas-1.json"}
```

- `?` es un **hueco**: «no sé qué va aquí, dime qué hace falta». Con un nombre detrás, `?una`, se distinguen varios.
- Encima de `⊢`, los datos; detrás, lo que se pide. Es el mismo panel que el de Lean.
- `elim` separa los casos y `grind` cierra cada uno.

En un crate, la respuesta se escribe así:

```antt
pub max {𝓁} : needs.max-needs {𝓁}
max = record { returns = λ known. elim known.if-x-y.branch [ inl way ↦ grind_qf | inr way ↦ grind_qf ] }
```

*Del repositorio oficial: [`tests/programs/separate/a/proofs`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/separate/a/proofs/Lib.antt).*

Asusta menos por partes:

- `needs.max-needs` es la lista de metas de `max`. Demostrar la función es rellenar esa ficha, un campo por meta.
- `λ known. …` recibe lo que se sabe. `known.if-x-y.branch` cuenta qué rama tomó el `if`.
- `{𝓁}` es un nivel de universo. Se copia tal cual.

### 3 · Que lo intente la máquina primero

Casi nunca hace falta escribir eso. Con una línea en `proofs/Lib.antt`, una táctica intenta todas las metas que no hayas contestado:

```antt
pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

Con ella, la meta de `max` no necesita respuesta. Tú solo ves las que quedan.

| Táctica | Para qué |
|---|---|
| `refl` | los dos lados se calculan y son iguales |
| `omega` | sumas, restas y comparaciones de números naturales |
| `grind_qf` | igualdades, aritmética y casos, sin usar lemas generales |
| `grind` | lo anterior y, además, los lemas que le des: `grind (lema1, lema2)` |
| `rw` | reescribir con una igualdad |

### 4 · Cuando la táctica dice que no

Un «no» de `omega` viene con una explicación. Esta es su respuesta a la meta falsa del capítulo 5, `low + high < 256`:

```
omega: the goal does not follow from what it read.
All of that holds, and the goal fails, at `low` = 127, `high` = 129.
```

Es un **contraejemplo**: 127 + 129 = 256. Léelo antes de tocar nada, porque hay dos posibilidades:

- **Los valores son posibles.** Hay un fallo en el programa, o falta un `requires`.
- **Los valores son imposibles.** La táctica no conoce un hecho que tú sí. Hay que dárselo: un `prove!`, un lema o un invariante mejor.

:::{important} El orden de las preguntas
Ante una meta abierta: primero, ¿es verdad? Después, ¿se sigue de lo que está escrito arriba? Y solo entonces, ¿con qué táctica?
:::

::::{div}
:class: afondo
### 5 · Lo que no hay que hacer

Hay atajos que cierran metas sin demostrar nada: debilitar el `ensures`, reforzar el `requires` hasta que nadie pueda llamar a la función, o poner `proved = False`. El compilador los acepta todos, porque no sabe qué querías prometer.

Es también lo que hay que vigilar si las demostraciones las escribe un modelo de lenguaje. La demostración no hace falta leerla. Los cambios en el **contrato**, sí.

Un buen hábito: cuando una función quede demostrada, estropea el cuerpo a propósito y comprueba que deja de compilar. Si sigue pasando, el contrato no dice lo que creías.
::::

## Conexiones

- `?` hace el papel de `sorry` en Lean: deja la demostración a medias y enseña lo que falta. Con una diferencia: con un hueco no hay ejecutable.
- En Lean el estado cambia táctica a táctica. En AnTT, una demostración es una **expresión**, y las tácticas son piezas que se colocan donde hace falta una.

## La grieta

Los programas que hemos demostrado hasta aquí iban de arriba abajo. En un bucle, la misma línea se ejecuta mil veces con valores distintos. ¿Qué se sabe en la vuelta 537? [Bucles: invariante y medida](09-bucles.md).

## Ejercicios

1. **Datos y pregunta.** En `let c = a - b;` con `requires { b ≤ a }`, di qué se sabe y qué se pide en la resta.
2. **Leer un contraejemplo.** `omega` rechaza `a * 2 < 256` con `a` = 128. En tu programa, `a` siempre es menor que 100. ¿Qué falta?
3. **Elegir táctica.** ¿Con cuál empezarías? (a) `above 5 [ 3, 8 ] ≡ 1`. (b) De `a < 256`, que `a - b < 256`. (c) Algo que depende de un `if`.

## Solucionario

1. Se sabe que `a` y `b` están en el rango de su tipo y que `b ≤ a`. Se pide que la resta no baje de cero, que es justo `b ≤ a`.
2. Un hecho: nadie ha escrito que `a < 100`. Va en el `requires` o, si sale de un cálculo anterior, en un `prove!` o en el `ensures` de la función que da `a`.
3. (a) `refl`: se calcula. (b) `omega`: aritmética.
   ```antt
   pub cabe-la-diferencia : (a b : ℕ) → a < 256 → a - b < 256
   cabe-la-diferencia a b h = omega
   ```
   (c) `grind_qf`, que separa casos. O la táctica por defecto, que empieza por ella.

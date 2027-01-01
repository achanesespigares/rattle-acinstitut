---
title: Escribir especificaciones
subtitle: Decir qué se quiere sin decir cómo se hace
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

La suma de una lista se define en una línea: la de la lista vacía es 0, y la de una lista con primer elemento *x* es *x* más la suma del resto. No dice en qué orden sumar ni qué variable usar. Dice **qué es**.

## La pregunta

¿Cómo se escribe una definición así para que un contrato pueda citarla?

## La idea

En la carpeta `specs/` se escriben funciones matemáticas en **AnTT**. No corren en el programa. No importa que sean lentas: importa que se vea a simple vista que dicen lo correcto.

:::{important} La especificación se lee; la demostración se comprueba
Nadie puede comprobar por ti que `specs/` dice lo que querías decir. Por eso debe ser más sencilla que el programa. Si te cuesta entenderla, todavía no es una buena especificación.
:::

## Construcción

### 1 · Una función sin casos

```antt
from Prim.Native.Nat use ℕ, ◌+◌

abbrev pub double : ℕ → ℕ
double n = n + n
```

- Un fichero de AnTT **no importa nada por su cuenta**, ni siquiera ℕ. Olvidar un `use` es el error más frecuente.
- `◌+◌` es el nombre del operador `+`: los círculos marcan el sitio de cada operando.
- `ℕ → ℕ` es el tipo: de un natural a otro.
- `pub` deja usarla desde fuera, y `abbrev` deja que las demostraciones **vean** su definición. Sin `abbrev`, `double` sería una caja cerrada.
- Los espacios importan: `n+n`, junto, sería el nombre de una variable.

### 2 · Una función sobre listas

Una lista solo puede ser de dos maneras: vacía, `[]`, o un elemento seguido de otra lista, `x ∷ rest`. Se escribe un caso para cada una:

```antt
abbrev pub total : List ℕ → ℕ
total [] = 0
total (x ∷ rest) = x + total rest

abbrev pub above : ℕ → List ℕ → ℕ
above _ [] = 0
above limit (x ∷ rest) = cond (ltb limit x) 1 0 + above limit rest
```

`above limit xs` cuenta cuántos elementos pasan de `limit`. En el segundo caso, `cond (ltb limit x) 1 0` vale 1 si `limit < x` y 0 si no: la condición, el valor si se cumple y el valor si no.

*`above` es de la referencia oficial, sección «A loop».*

### 3 · Probar una definición

Antes de usar una definición, conviene probarla con un caso conocido. Si los dos lados se calculan y coinciden, la demostración es `refl`, «es lo mismo»:

```antt
pub dos-por-encima : above 5 [ 3, 8, 5, 9 ] ≡ 2
dos-por-encima = refl

pub suma-de-tres : total [ 10, 20, 12 ] ≡ 42
suma-de-tres = refl
```

Es un test, con una diferencia: lo comprueba el demostrador, y si falla, el fichero no se acepta. Otra vez los espacios: `[ 3, 8 ]`, separado de los corchetes.

### 4 · Usarla en un contrato

```rust
#[total]
fn count_above(readings: &[u32], limit: u32) -> usize
    ensures { result ≡ specs.above limit readings.now }
```

*De la referencia oficial, sección «A loop».*

`readings.now` es la lista a la que apunta la referencia. El siguiente capítulo explica ese `.now`.

### 5 · Definir o caracterizar

Hay dos maneras de decir lo mismo:

- **Definir** el resultado: «es `largest xs`», con la función del ejercicio 1.
- **Caracterizarlo** por sus propiedades, si la lista no está vacía: «no es menor que ninguno de los elementos, y es uno de ellos».

La primera suele ser más fácil de usar en las demostraciones. La segunda, más fácil de leer, y deja libertad al programa. Para ordenar una lista, por ejemplo, se pide que el resultado esté ordenado y tenga los mismos elementos, sin decir por qué método.

::::{div}
:class: afondo
### 6 · Dos naturales y una resta que se para

AnTT tiene **dos** tipos de números naturales. El de `Prim.Native.Nat` es el de los programas: calcula deprisa y es el que entienden `omega` y `grind`. El de `std.Nat` se construye sumando de uno en uno y sirve para otras cosas. Lo mismo pasa con `length`: la que encaja en un contrato es la de `native.List`.

Otra sorpresa: en los naturales de AnTT no hay negativos, así que `3 - 5` vale **0**. Y `n / 0` también vale 0. En un contrato, `a - b` puede no significar lo que parece si no se sabe que *b* ≤ *a*. Es lo mismo que pasa en Lean.

### 7 · Y si el programa ya es la definición

A veces lo más claro es el propio programa: un intérprete, por ejemplo. Un contrato no puede llamar a una función de Rattle, así que se escribe un **gemelo** en AnTT y se demuestra, con un `ensures`, que los dos hacen lo mismo. Así funciona el [compilador verificado](https://github.com/anthropics/rattle/blob/main/rattle/examples/exprc/README.md) que trae el repositorio como ejemplo.
::::

## Conexiones

- `total` y `above` son definiciones **recursivas**, como el factorial en Python o las funciones con `match` de Lean.
- Que haya un caso para `[]` y otro para `x ∷ rest` adelanta cómo se demostrará algo sobre ellas: por inducción, en el capítulo 10.

## La grieta

`readings.now`, y no `readings`. ¿Por qué una referencia necesita apellido? Porque lo que hay al otro lado puede cambiar: [Referencias: antes y después](07-referencias.md).

## Ejercicios

1. **Leer.** ¿Qué calcula esta función? ¿Cuánto vale en `[ 3, 8, 5, 9 ]`?
   ```antt
   abbrev pub largest : List ℕ → ℕ
   largest [] = 0
   largest (x ∷ rest) = cond (ltb x (largest rest)) (largest rest) x
   ```
2. **Escribir.** Define `below`, que toma un límite y una lista y devuelve la **lista** de los elementos menores que el límite. Pista: `xs ++ ys` junta dos listas.
3. **Probar.** Escribe un test para `below`.
4. **Una definición discutible.** `largest [] = 0`. ¿Te parece bien? ¿Qué alternativa hay?

::::{div}
:class: afondo
5. **La resta.** ¿Es cierto en AnTT que `a - b + b ≡ a` para todos los naturales?
::::

## Solucionario

1. El mayor de la lista. En `[ 3, 8, 5, 9 ]` vale 9.
2. ```antt
   abbrev pub below : ℕ → List ℕ → List ℕ
   below _ [] = []
   below limit (x ∷ rest) = cond (ltb x limit) [ x ] [] ++ below limit rest
   ```
3. ```antt
   pub los-de-debajo : below 5 [ 3, 8, 1, 9 ] ≡ [ 3, 1 ]
   los-de-debajo = refl
   ```
4. Es una decisión: con naturales, 0 no molesta mucho, pero no se distingue «vacía» de «el mayor es 0». Lo más claro es que la función devuelva una `Option` o que el contrato pida una lista no vacía.

::::{div}
:class: afondo
5. No. Con *a* = 3 y *b* = 5, `3 - 5 + 5` vale 5. Hace falta la hipótesis *b* ≤ *a*.
::::

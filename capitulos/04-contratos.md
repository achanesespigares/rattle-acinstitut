---
title: Contratos
subtitle: Lo que se pide y lo que se promete
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

En matemáticas, un teorema tiene dos partes: hipótesis y conclusión. «Si *f* es continua en [*a*, *b*] y cambia de signo, entonces tiene una raíz». Quien lo **usa** comprueba las hipótesis y se lleva la conclusión. Quien lo **demuestra** parte de las hipótesis y llega a la conclusión.

## La pregunta

¿Se puede escribir así una función? ¿Qué cambia para quien la llama y para quien la escribe?

## La idea

Un **contrato** son esas dos partes, escritas junto a la función.

| Cláusula | Se lee | Quien **llama** | Quien **escribe** la función |
|---|---|---|---|
| `requires { P }` | «necesito que *P*» | lo demuestra | lo da por sabido |
| `ensures { Q }` | «prometo que *Q*» | lo da por sabido | lo demuestra |

La tabla es simétrica: lo que uno demuestra, el otro lo recibe.

## Construcción

### 1 · Una promesa

```rust
#[total]
pub fn max(x: u8, y: u8) -> u8
    ensures { result ≡ specs.larger x y }
{
    if x < y { y } else { x }
}
```

*Del repositorio oficial: [`tests/programs/separate/a`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/separate/a/src/lib.rt).*

- `result` es lo que devuelve la función.
- `≡` es «es igual a». No es el `==` del programa, que calcula `true` o `false`: es la igualdad de las matemáticas, algo que se demuestra.
- `specs.larger` es una definición del propio crate, escrita en AnTT en la carpeta `specs/`.
- En AnTT las funciones se aplican **sin paréntesis**: `larger x y`, y no `larger(x, y)`.
- `#[total]` promete, además, que la función termina y que no entra en pánico.

Y esto es `larger`, en `specs/Lib.antt`:

```antt
abbrev pub larger : ℕ → ℕ → ℕ
larger x y = cond (ltb x y) y x
```

La primera línea dice que toma dos números naturales y da otro. La segunda, que si *x* < *y* vale *y*, y si no, *x*.

:::{tip} Predice
Con *x* = 3 e *y* = 7 el programa pasa por una rama del `if`. ¿Por cuántas tiene que pasar la demostración?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/04-contratos-1.json"}
```

### 2 · Una condición

`double` solo funciona si el doble cabe en un `u8`:

```rust
#[total]
pub fn double(n: u8) -> u8
    requires { n < 128 }
    ensures { result ≡ 2 * n }
{
    n + n
}
```

Quien la llame con un literal no tiene que hacer nada: que 21 < 128 se demuestra solo. Quien la llame con una variable tendrá que saber algo de ella. Por ejemplo, dentro de un `if`:

```rust
if edad < 128 {
    double(edad)
} else {
    255
}
```

En la primera rama se sabe que `edad < 128`, y con eso basta.

:::{important} El contrato no se ejecuta
Nada comprueba el `requires` mientras corre el programa. No hay un `if` escondido. Si la llamada no estuviera demostrada, no habría programa.
:::

### 3 · Los números de un contrato son números de verdad

Dentro de las llaves de una cláusula, un `u8` es un **número natural**, sin límite de 255. Por eso `2 * n` no desborda nunca en el contrato, aunque `n + n` sí pueda hacerlo en el programa. Es lo que permite decir qué debería salir y compararlo con lo que sale.

| En el programa | En el contrato |
|---|---|
| `u8`, `u32`, `usize`… | ℕ, los naturales |
| `i32`, `i64`… | ℤ, los enteros, con operadores propios: `x <ℤ pos 100` |
| `bool` | `Bool`; para afirmar que es cierto, `b ≡ true` |
| `Vec<T>`, `[T; N]` | la lista de sus elementos |

Los símbolos de la lógica: `×` es «y», `⊎` es «o», `→` es «implica».

### 4 · Una promesa floja también se demuestra

Mira este contrato:

```rust
#[total]
pub fn max(x: u8, y: u8) -> u8
    ensures { x ≤ result }
{
    255
}
```

Se cumple: 255 no es menor que ningún `u8`. Pero casi nunca es el máximo de *x* e *y*. El compilador ha demostrado exactamente lo que se le ha pedido.

Un contrato que determina el máximo necesita tres cosas: que no sea menor que *x*, que no sea menor que *y* y que sea uno de los dos. En AnTT se puede comprobar que con eso ya no hay más que un resultado posible:

```antt
pub solo-puede-ser-ese
    : (x y r : ℕ) → x ≤ r → y ≤ r → (r ≡ x) ⊎ (r ≡ y) → r ≡ larger x y
solo-puede-ser-ese x y r px py uno = grind
```

Se lee: para todos *x*, *y* y *r*, si *x* ≤ *r*, *y* ≤ *r* y *r* es uno de los dos, entonces *r* es `larger x y`. La palabra `grind` es una táctica que busca la demostración sola.

::::{div}
:class: afondo
### 5 · Las marcas, una a una

| Se escribe | Promete |
|---|---|
| nada | No hay comportamiento indefinido ni entrada o salida por su cuenta. Puede entrar en pánico o no terminar. |
| `#[never_panics]` | No entra en pánico. |
| `#[total]` | No entra en pánico y termina, si ningún hilo se queda sin turno. |
| `#[unconfined]` | Al revés: **permite** entrada y salida, como `println!`. |

`#![total]`, con admiración y al principio del fichero, vale para todo el crate, y `#[partial]` libra de ello a una función.

Una función total no hace entrada ni salida, porque una llamada al sistema puede quedarse esperando para siempre. Por eso un `main` que usa `println!` no puede ser total ni prometer nada. Lo habitual es poner el contrato en una función aparte y dejar que `main` la llame y escriba.

Ninguna marca descarta que se agote la pila. Es un límite conocido, y vuelve en el capítulo 14.
::::

## Conexiones

- En el libro de Lean, `h : p → q` se demuestra con `intro` y se usa con `apply`. Un `requires` con su `ensures` es esa misma flecha: `requires` va a la izquierda, `ensures` a la derecha.
- La igualdad `≡` es la `=` de Lean, y `==` del programa es su `decide`.

## La grieta

Hemos dicho que `n + n` «puede desbordar» y que hay que demostrar que no lo hace. ¿Qué otras operaciones piden algo? Más de las que parece: [Operadores que piden una demostración](05-operadores.md).

## Ejercicios

1. **¿Quién demuestra?** `fn raiz(n: u32) -> u32 requires { 0 < n }`. ¿Quién demuestra que `n` es positivo?
2. **Escribe el contrato.** Una función `min(x: u8, y: u8) -> u8`. Escribe tres cláusulas `ensures` que determinen el resultado.
3. **Demasiado fácil.** ¿Qué función, la más corta posible, cumple `ensures { result ≤ x }` para un `x: u8` y no sirve para nada?
4. **El contrato imposible.** ¿Qué pasa con una función con `requires { 1 ≡ 2 }`? ¿Se puede escribir? ¿Se puede llamar?

::::{div}
:class: afondo
5. **Una marca que sobra.** ¿Hace falta escribir `#[never_panics]` en una función que ya es `#[total]`?
::::

## Solucionario

1. Quien la llama. Dentro de `raiz` se da por sabido.
2. ```rattle
   ensures no_pasa_de_x { result ≤ x }
   ensures no_pasa_de_y { result ≤ y }
   ensures es_uno { (result ≡ x) ⊎ (result ≡ y) }
   ```
   Cada cláusula puede llevar nombre, y ayuda a leer las metas.
3. La que devuelve siempre `0`.
4. Se puede escribir, y dentro se puede demostrar cualquier cosa, porque se parte de algo falso. Pero nadie podrá llamarla: nadie puede demostrar que 1 es igual a 2. Es el «de lo falso se sigue todo» de la lógica.

::::{div}
:class: afondo
5. No. `#[total]` incluye que no haya pánico.
::::

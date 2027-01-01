---
title: Chuleta
subtitle: Rattle en una página, para tener al lado
---

## El contrato

| Se escribe | Significa |
|---|---|
| `requires { P }` | quien llama demuestra *P* |
| `ensures nombre { Q }` | la función promete *Q* |
| `#[total]` | termina y no entra en pánico |
| `#[never_panics]` | no entra en pánico |
| `#[unconfined]` | puede hacer entrada y salida |
| `prove! { P };` | *P* se demuestra aquí y se sabe después |
| `ghost nombre: { P },` | invariante de un tipo |
| `requires io` · `always io` · `ensures io` | lo mismo, sobre las llamadas al sistema |

## Los valores dentro de un contrato

| En el código | En el contrato |
|---|---|
| lo que devuelve | `result` |
| `x: &T` | `x.now` |
| `x: &mut T` | `x.old`, `x.new` |
| `u8`, `u32`, `usize` | ℕ |
| `i32`, `i64` | ℤ, con `<ℤ`, `+ℤ`, `pos 5` |
| `Vec<T>`, `[T; N]` | la lista de sus elementos |
| `f(a, b)` | `f a b` |
| `xs.len()` | `length xs.now` |
| una constante `K` | `types.K` |

## Los símbolos

| Símbolo | Se lee | Símbolo | Se lee |
|---|---|---|---|
| `≡` | es igual a | `×` | y |
| `≢` | es distinto de | `⊎` | o |
| `→` | implica; función | `¬` | no |
| `≤` `<` | menor o igual, menor | `λ x. e` | la función que a *x* le da *e* |
| `[]` | lista vacía | `x ∷ xs` | *x* seguido de *xs* |
| `++` | juntar listas | `⊢` | lo que se pide |

En AnTT los espacios separan nombres: se escribe `n + 1` y `[ 1, 2 ]`, nunca `n+1` ni `[1, 2]`.

## Las operaciones que piden demostración

| Operación | Se demuestra |
|---|---|
| `+` `-` `*` | que cabe |
| `/` `%` | que el divisor no es cero y que cabe |
| `a[i]` | que `i` está dentro |
| `as` | que cabe en el tipo nuevo |
| `<<` `>>` | que el desplazamiento no es negativo y es menor que el número de bits |
| `f32`, `f64` | que no es NaN |

## Las tácticas

| Táctica | Para |
|---|---|
| `refl` | lo que se calcula |
| `omega` | aritmética de naturales |
| `grind_qf` | casos, igualdades y aritmética |
| `grind (lema)` | lo anterior, con los lemas que le des |
| `rw igualdad` | reescribir |
| `elim h [ … ]` | separar casos |
| `?nombre` | dejar un hueco y ver qué falta |

## Un bucle, en tres preguntas

1. ¿Qué es cierto en todas las vueltas? Lo hecho, más lo que falta, da el total.
2. ¿Qué número baja en cada vuelta?
3. ¿Qué límites, longitudes o invariantes hay que recordar?

## Una meta abierta, en tres preguntas

1. ¿Es verdad?
2. ¿Se sigue de lo que está escrito arriba?
3. ¿Con qué táctica o con qué lema?

## Las órdenes

| Orden | Hace |
|---|---|
| `bazel run //PAQUETE:NOMBRE.dev` | comprueba lo que ha cambiado |
| `… -- --only PREFIJO` | solo esas funciones |
| `bazel build //PAQUETE` | comprueba todo: el veredicto |
| `antt check src` | comprueba un proyecto de AnTT |
| `antt check --allow-holes FICHERO` | comprueba un fichero y enseña los huecos |

## De Rust a Rattle

| En Rust | En Rattle |
|---|---|
| `struct` se destruye solo | hace falta `#[derive(Drop)]` |
| `+` se comprueba o da la vuelta | se demuestra, o se usa `wrapping_add` |
| un pánico sale de las llamadas y destruye sus valores | un pánico aborta |
| `unsafe`: «fíate» | `unsafe`: «demuéstralo a mano» |
| Cargo | Bazel |

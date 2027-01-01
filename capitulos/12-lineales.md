---
title: Tipos lineales y pánico
subtitle: Valores que no se pueden olvidar
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Un cheque sin cobrar, un fichero sin cerrar, una reserva sin confirmar. Hay cosas que no basta con dejar de usar: hay que hacer algo con ellas.

## La pregunta

¿Puede un lenguaje impedir que se te **olvide** un valor?

## La idea

En Rattle, un tipo es **lineal** si no se dice otra cosa: cada valor hay que consumirlo exactamente una vez. Ni dos veces, ni ninguna.

| Tipo | Usarlo dos veces | Dejar que se pierda |
|---|---|---|
| lineal (lo normal en Rattle) | no | **no** |
| con `Drop` (lo normal en Rust) | no | sí: se destruye solo |
| con `Copy` (los números, por ejemplo) | sí | sí |

## Construcción

### 1 · Un tique que hay que gastar

```rust
struct Ticket(u8);

fn main() -> u8 {
    let ticket = Ticket(7);
    let Ticket(number) = ticket;
    number
}
```

- `Ticket(7)` crea el valor. A partir de ahí hay una deuda.
- `let Ticket(number) = ticket;` lo **desmonta**: nombra todos sus campos y lo consume.
- Sin esa línea, el compilador rechaza el programa, porque `ticket` se perdería al acabar `main`.

El programa devuelve 7.

### 2 · Decir que se puede tirar

Para el comportamiento de Rust, se pide:

```rust
#[derive(Drop)]
struct Pause {
    is_over: bool,
}
```

*De la guía oficial, sección «Types are linear unless they implement `Drop`».*

También afecta al código genérico. Una función que tira un valor de tipo `T` tiene que pedir `T: Drop`, porque `T` podría ser lineal.

:::{tip} El error más frecuente al llegar de Rust
Escribir un `struct`, usarlo como siempre y recibir una queja de que se pierde. La solución casi siempre es `#[derive(Drop)]`. Si de verdad no debe perderse, la queja es la función que buscabas.
:::

### 3 · El pánico aborta

En Rust, un pánico va saliendo de las llamadas pendientes y destruyendo sus valores por el camino. En Rattle no: el proceso **muere en el acto**, con la señal `SIGILL`, y no se ejecuta ningún destructor.

Eso simplifica las demostraciones, porque no hay caminos ocultos. Y tiene una consecuencia práctica: no cuentes con un destructor para guardar los datos si algo va mal.

::::{div}
:class: afondo
### 4 · Un `match` también consume

Un `enum` lineal se consume solo si **cada** rama recoge sus campos lineales. Incluso una rama que entra en pánico: se escribe `Some(_rest) => unreachable!()`, con nombre para lo que se recoge.

Un bucle `for` destruye su iterador al acabar, así que para sacar elementos lineales de una colección se usa `while let`.

Y lineal no quiere decir «sin fugas». Un valor puede quedarse para siempre en una variable estática o en un ciclo de `Rc`. No se olvida por descuido, pero tampoco se garantiza que llegue a su destino.

### 5 · Otras diferencias con Rust

- **El código genérico se demuestra una vez**, para todos los tipos que cumplen sus condiciones, y se puede compilar una sola vez, como en Swift. En Rust se genera una copia por tipo.
- **`str`, `[T]` y `dyn Trait` no son tipos** por sí mismos. Sí lo son `&str`, `&[T]` o `Box<dyn Trait>`.
- **No hay** macros procedimentales, `union`, `static mut` ni gestor de paquetes.
- **`lock()` y `join()`** dan su resultado directamente, sin `unwrap()`.
::::

## Conexiones

- Rust es **afín**: cada valor se usa como mucho una vez. Rattle es **lineal**: exactamente una. La diferencia es solo el «ninguna».
- En lógica existe la **lógica lineal**, donde una hipótesis se gasta al usarla. «Tengo un euro» y «con un euro compro un café» dan «tengo un café», pero ya no «tengo un euro».

## La grieta

Un solo dueño, un solo escritor, nada que se pierda. ¿Qué queda de ese orden cuando hay **dos hilos** a la vez, o cuando el programa habla con el exterior? [Hilos y entrada y salida](13-hilos-es.md).

## Ejercicios

1. **¿Compila?** Con `struct Ticket(u8);`, di si acepta cada cuerpo: (a) `let t = Ticket(1); 0`; (b) `let t = Ticket(1); let Ticket(n) = t; n`; (c) `let t = Ticket(1); let Ticket(a) = t; let Ticket(b) = t; a`.
2. **Elegir.** ¿Lineal, `Drop` o `Copy`? Un punto (*x*, *y*), una transacción de base de datos abierta, una cadena de texto.
3. **Un `Drop` peligroso.** ¿Qué se pierde al poner `#[derive(Drop)]` a la transacción?

## Solucionario

1. (a) No: `t` se pierde. (b) Sí. (c) No: `t` se consume dos veces.
2. El punto, `Copy`. La transacción, lineal: hay que confirmarla o cancelarla. El texto, `Drop`: copiarlo cuesta, pero tirarlo no hace daño.
3. La garantía de que alguien decide. Se podría abrir una transacción, olvidarla y que el compilador no dijera nada.

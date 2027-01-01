---
title: "Referencias: antes y después"
subtitle: Prestar un valor y contar qué le ha pasado
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Le dejas un libro a un compañero. Hay dos formas de hacerlo: que lo lea y te lo devuelva igual, o que lo subraye y te lo devuelva subrayado. En las dos sigue siendo tuyo.

En Rattle, como en Rust, cada valor tiene un solo **dueño**, que puede prestarlo de esas dos formas.

## La pregunta

Si una función recibe un valor prestado y lo cambia, ¿cómo dice su contrato qué ha cambiado, si el nombre es el mismo antes y después?

## La idea

Con apellidos.

| Préstamo | Permite | En el contrato |
|---|---|---|
| `&T` | leer; puede haber muchos a la vez | `x.now`, el valor al que apunta |
| `&mut T` | escribir; solo puede haber uno | `x.old`, el valor al llamar, y `x.new`, el valor al terminar el préstamo |

## Construcción

### 1 · Sumar uno

:::{tip} Predice
Tras llamar a `add_one(&mut a)`, ¿qué sabe de `a` quien la ha llamado, si no puede ver el cuerpo de la función?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/07-referencias-1.json"}
```

- `&mut a` presta `a` para escribir. Mientras dura el préstamo, nadie más puede usar `a`.
- `*n += 1` cambia lo que hay **al otro lado** de `n`.
- `n.new ≡ n.old + 1` cuenta la historia completa: qué había y qué queda.
- Quien llama trabaja solo con el contrato. Se puede cambiar el cuerpo de `add_one` sin tocar la demostración de `eight`, mientras el contrato siga igual.

### 2 · Añadir a un vector

El contrato de `push`, en la guía oficial:

```rust
pub fn push(&mut self, value: T)
    ensures { self.new ≡ self.old ++ [ value ] }
```

«El vector nuevo es el viejo con `value` al final». Una línea, y no dice nada de memoria, capacidad ni copias. Todo eso existe en el cuerpo y está demostrado, pero a quien usa `push` no le hace falta.

### 3 · Lo que no se dice, se pierde

:::{warning} Una promesa a medias
Con `ensures { length self.new ≡ length self.old + 1 }`, quien llame a `push` sabrá que hay un elemento más. No sabrá cuál, ni que los demás siguen ahí. Y no podrá demostrarlo, aunque sea verdad.
:::

El contrato es **todo** lo que ve quien llama. Si una demostración se atasca justo después de una llamada, lo primero es mirar si el `ensures` de esa función cuenta bastante.

### 4 · Prestar una parte

Una función puede devolver un préstamo de un trozo. Este método presta el elemento `index` de un vector para que lo cambies:

```rust
pub fn at_mut(&mut self, index: usize) -> &mut T
    requires { index < length self.old }
    ensures is_element { specs.IsAt self.old index result.old }
    ensures writes_back { self.new ≡ specs.set self.old index result.new }
```

*Del repositorio oficial: [`tests/programs/vec/vec`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/vec/vec/src/lib.rt).*

La segunda promesa habla del **futuro**: el vector final será el de antes con `result.new` en la posición `index`, sea cual sea el valor que dejes ahí. Cuando se escribe la función, ese valor todavía no existe.

::::{div}
:class: afondo
### 5 · Un valor que aún no existe

¿Cómo se demuestra algo sobre `result.new` antes de que quien llama lo haya escrito? La técnica se llama **profecía**: se le pone nombre al valor final, se razona con ese nombre y, cuando el préstamo termina, se averigua cuál era. RustHorn la llevó a Rust, RustHornBelt (2022) demostró que también funciona cuando hay código `unsafe` por debajo, y la lógica de Rattle se apoya en ese trabajo.

El **comprobador de préstamos** asegura que hay un solo escritor. Gracias a eso, si tienes `&mut a`, nadie más está cambiando `a`, y «el valor de antes» y «el de después» tienen sentido. En un lenguaje donde varios punteros pueden escribir en el mismo sitio, este contrato no bastaría.
::::

## Conexiones

- En Python, una función que recibe una lista y la modifica no lo dice en ninguna parte: hay que leer el cuerpo o fiarse de la documentación. `.old` y `.new` son esa documentación, demostrada.
- En física es la forma de contar un proceso: estado inicial, estado final y la ley que los une.

## La grieta

Hemos visto metas cerrarse solas, con una etiqueta que ponía `omega` o `grind_qf`. ¿Y cuando no se cierran? ¿Qué aspecto tiene una meta de verdad y cómo se responde? [Leer una meta](08-metas.md).

## Ejercicios

1. **¿Qué préstamo?** Di si necesitan `&T`, `&mut T` o el valor entero: imprimir una lista, vaciarla, sumarla.
2. **El contrato de intercambiar.** Escribe el `ensures` de `fn swap(a: &mut u8, b: &mut u8)`.
3. **Vaciar.** Escribe el `ensures` de `fn clear(&mut self)` para un vector.
4. **Una promesa peligrosa.** `fn sort(items: &mut [u32]) ensures { specs.IsSorted items.new }`. Escribe un cuerpo que la cumpla y no ordene nada.

## Solucionario

1. Imprimir y sumar, `&T`. Vaciar, `&mut T`.
2. ```rattle
   ensures { (a.new ≡ b.old) × (b.new ≡ a.old) }
   ```
3. `ensures { self.new ≡ [] }`.
4. Poner todos los elementos a cero: `for x in items { *x = 0; }`. La lista queda ordenada. Falta prometer que `items.new` tiene los mismos elementos que `items.old`, quizá en otro orden.

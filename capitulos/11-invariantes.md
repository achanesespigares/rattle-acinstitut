---
title: Invariantes de tipo y modelos
subtitle: Propiedades que viajan con los datos
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Si alguien te da una fracción «irreducible», no compruebas el máximo común divisor: la palabra ya lo dice. Quien la construyó se ocupó.

## La pregunta

¿Se puede poner una palabra así a un tipo de datos, de manera que quien lo recibe la aproveche y quien lo construye no pueda saltársela?

## La idea

Dos añadidos a un `struct`, que existen solo en las demostraciones:

- un **invariante**: una propiedad que cumplen todos los valores del tipo;
- un **modelo**: el objeto matemático que representa el valor en los contratos.

Los dos se escriben con la palabra `ghost`, fantasma. No ocupan memoria ni tiempo.

## Construcción

### 1 · Un número siempre par

```rust
use std::marker::Model;

#[derive(Drop)]
pub struct Even {
    n: u8,
    ghost even: { n % 2 ≡ 0 },
}

impl Model for Even {
    ghost Value = { ℕ };
    ghost Even = { λ n. n };
}

impl Even {
    #[total]
    pub fn new() -> Even
        ensures { result ≡ 0 }
    {
        Even { n: 0 }
    }
}
```

*De la guía oficial, sección «Invariants and models».*

- `ghost even` es el invariante. Parece un campo, pero solo existe para el demostrador.
- `ghost Value = { ℕ }` dice que un contrato ve un `Even` como un número natural.
- `ghost Even = { λ n. n }` dice qué número: el del campo `n`. En general, `λ` recibe los campos y calcula el modelo.
- Gracias al modelo, `new` promete `result ≡ 0`. Sin él habría que hablar de un `Even` con sus campos.

### 2 · Cambiarlo sin romperlo

Le añadimos un método que pasa al siguiente par:

:::{tip} Predice
¿Qué meta aparece al salir de `next` que no aparecería si `n` fuera un `u8` suelto?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/11-invariantes-1.json"}
```

El invariante se **recibe** al entrar y se **entrega** al salir. A mitad de camino se puede romper un momento, mientras se cambian los campos. La cuenta que lo cierra:

```antt
pub sigue-par : (n : ℕ) → n % 2 ≡ 0 → (n + 2) % 2 ≡ 0
sigue-par n par = omega
```

### 3 · Esconder lo de dentro

El modelo permite cambiar la implementación sin tocar a quien la usa. En el repositorio hay un **árbol de búsqueda** que desde fuera se ve como un conjunto:

```rust
pub struct Tree {
    key: u8,
    left: Option<Box<Tree>>,
    right: Option<Box<Tree>>,
    ghost smaller: { (k : ℕ) → (specs.keys left).has k ≡ true → k < key },
    ghost larger: { (k : ℕ) → (specs.keys right).has k ≡ true → key < k },
}
```

```rust
pub fn contains(&self, key: u8) -> bool
    ensures { result ≡ self.now.has key }
```

*Del repositorio oficial: [`tests/programs/set/tree`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/set/tree/src/lib.rt).*

`contains` mira **un solo lado** del árbol. Es correcto solo porque el invariante asegura que a la izquierda están los menores y a la derecha los mayores. Y su contrato no menciona ni árboles ni lados: dice si la clave está en el conjunto.

:::{important} Tres textos, tres lectores
El **modelo** es para quien usa el tipo. El **invariante**, para quien escribe sus métodos. El **código**, para la máquina.
:::

::::{div}
:class: afondo
### 4 · Cuándo se exige el invariante

Se pide lo más tarde posible: cuando el valor se usa entero o cuando se devuelve el préstamo, y no después de cada asignación. Por eso un bucle que cambia un campo solo conserva lo que diga **su** invariante, y no el del tipo.

Hay otro detalle que desconcierta. En un tipo con modelo, las demostraciones de un método no conocen el invariante hasta que el código toca un campo (para simplificar, el visualizador de arriba lo enseña desde el principio). Si una meta no sale y parece obvia por el invariante, una línea como `let _n = self.n;` puede bastar.

Y desde fuera, el invariante **no se ve**. Si quieres que quien usa `Even` sepa que el número es par, prométeselo en el `ensures` de un método.
::::

## Conexiones

- Es la **encapsulación** de la programación orientada a objetos, con una diferencia: aquí la clase no solo esconde sus datos, sino que demuestra que los mantiene en orden.
- Un `Even` se parece al subtipo `{n : ℕ // Even n}` del libro de Lean: un número junto a la prueba de que es par.

## La grieta

Encima de `Even` hay un `#[derive(Drop)]`, y no hemos dicho para qué sirve. ¿Qué pasa si se quita? Un programa que cree un `Even` y lo deje perderse no compila, por un motivo que en Rust no existe: [Tipos lineales y pánico](12-lineales.md).

## Ejercicios

1. **Escribe el invariante** de un `Percent { value: u8 }` que nunca pasa de 100.
2. **¿Se conserva?** Un método suma dos `Even`. ¿Qué hay que demostrar, además del invariante?
3. **Elegir modelo.** ¿Qué modelo le pondrías a una pila hecha con un vector y un contador? ¿Y a una fecha con día, mes y año?
4. **Un invariante de más.** ¿Qué pasa si escribes `ghost raro: { n < 0 }` para un `u8`?

## Solucionario

1. `ghost at_most: { value ≤ 100 },`.
2. Que la suma cabe en un `u8`. El invariante sale solo:
   ```antt
   pub suma-de-pares : (a b : ℕ) → a % 2 ≡ 0 → b % 2 ≡ 0 → (a + b) % 2 ≡ 0
   suma-de-pares a b pa pb = omega
   ```
3. A la pila, la lista de sus elementos: `ghost Value = { List T }`. A la fecha, según para qué: el número de días desde una fecha fija es cómodo para comparar y restar.
4. Que ningún valor lo cumple. El tipo se puede declarar, pero nadie podrá construir uno.

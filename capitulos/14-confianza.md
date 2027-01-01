---
title: En qué hay que confiar
subtitle: Lo que una demostración no cubre
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Un teorema de geometría vale en el plano ideal. Sobre un papel arrugado, los ángulos no suman 180°. La demostración es correcta. Lo que falla es que el papel no es el plano.

## La pregunta

Cuando Rattle dice que un ejecutable está verificado, ¿qué está suponiendo del mundo?

## La idea

Toda verificación tiene tres capas que mirar: **el enunciado** (¿dice lo que quiero?), **las herramientas** (¿comprueban bien?) y **el modelo** (¿se parece a la máquina de verdad?). Las demostraciones de Rattle no cubren ninguna de las tres. Reducen todo lo demás a ellas.

## Construcción

### 1 · Lo que garantiza

Según la documentación oficial, si la base de confianza es correcta, toda ejecución de un programa verificado:

- no tiene comportamiento indefinido, con ninguna entrada ni orden de los hilos;
- cumple el contrato de `main`;
- termina, si `main` es total, ningún hilo se queda sin turno y Linux contesta.

### 2 · Lo que no

- **Que no se agote la pila o la memoria.** Un programa verificado puede abortar por eso. Como la garantía lo permite en cualquier llamada, hay que **ejecutarlo** para saber que avanza.
- **Cuánto tarda, cuánta memoria usa** o si filtra un secreto por el tiempo que tarda.
- **Qué queda en el disco.** El contrato habla de llamadas al sistema, no de lo que hace el disco con ellas.
- **Nada**, si se compiló sin demostraciones.

### 3 · En qué se confía

| Pieza | Por qué importa |
|---|---|
| El frontal | Traduce tu código a MIR, y las demostraciones son sobre MIR. Si traduce mal, se demuestra otro programa. |
| AnTT | Es quien dice «vale». Su núcleo es nuevo, y ninguna persona lo ha leído línea a línea. |
| El modelo de x86 y de Linux | Está probado contra los de verdad, no demostrado. |
| El ejecutable `rattle` | Su generador de código está demostrado como texto, pero el ejecutable que usas no. |
| Los contratos de la biblioteca | Se leen, como los tuyos. |

El documento de amenazas del proyecto enumera también **fallos conocidos**. Conviene [leerlo en su sitio](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md).

### 4 · Contratos que engañan

Esta es la parte que depende de ti. El compilador acepta estos contratos sin avisar:

**Un nombre que no es lo que parece.** En un patrón, el nombre de una constante crea una variable nueva:

```rust
ensures { elim result [ Some LIMIT ↦ ⊤ | _ ↦ ⊥ ] }
```

Parece decir «el resultado es `Some` del límite». Dice «el resultado es `Some` de algo». Lo correcto es nombrar la constante:

```rust
ensures { result ≡ Some types.LIMIT }
```

**Una resta que se para.** En los naturales, `a - b` vale 0 si *b* es mayor. `ensures { result ≡ a - b }` lo cumple una función que devuelve 0 en ese caso.

**Una promesa que solo mira un lado.** `result ≡ None → …` no dice nada de cuando el resultado es `Some`.

:::{important} El hábito
Cubre todos los casos del resultado. Di qué cambia y qué no. Después, estropea el cuerpo de la función y comprueba que el compilador se queja.
:::

::::{div}
:class: afondo
### 5 · `unsafe`, y por qué aquí significa otra cosa

En Rust, un bloque `unsafe` quiere decir «compilador, fíate de mí». En Rattle quiere decir «esto no lo ve el comprobador de préstamos, así que se demuestra en la lógica». El código `unsafe` se verifica como el resto.

```rust
#[total]
pub fn at(&self, index: usize) -> &T
    requires { index < length self.now }
    ensures { specs.IsAt self.now index result.now }
{
    unsafe { &*self.buffer.as_ptr().add(index) }
}
```

*Del repositorio oficial: [`tests/programs/vec/vec`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/vec/vec/src/lib.rt).*

El precio es que esas demostraciones se escriben **a mano**, en **lógica de separación**. Es una lógica en la que `P ∗ Q` no solo dice que se cumplen *P* y *Q*, sino que hablan de trozos **distintos** de memoria. Así se puede cambiar uno sin preocuparse por el otro.

Es mucho más trabajo, y la guía para agentes del repositorio recomienda evitarlo si se puede: índices, `Slot` o las colecciones de la biblioteca suelen bastar.

### 6 · Axiomas

Un axioma es un hecho que se acepta sin demostrar. Por defecto no se puede usar ninguno. Si hace falta el tercio excluso o el axioma de elección, se dice en el fichero de Bazel, y al verificar el programa se imprimen todos.

Las funciones de C que llame tu programa entran por esta puerta: su contrato es un axioma. Uno falso estropea **todas** las garantías, no solo las suyas.
::::

## Conexiones

- En el libro de Lean basta con confiar en el núcleo y en los axiomas. Aquí se añaden dos capas: la traducción del programa y el modelo de la máquina.
- En ciencia es la diferencia entre un **modelo** y la realidad: la deducción puede ser impecable y el modelo, una aproximación. El capítulo siguiente cuenta un caso famoso, el de una búsqueda binaria demostrada y equivocada.

## La grieta

Ya están todas las piezas: contratos, metas, invariantes, medida y el hábito de desconfiar del enunciado. Toca usarlas juntas en un programa que casi todo el mundo escribe mal la primera vez: [La búsqueda binaria](15-proyecto.md).

## Ejercicios

1. **¿Qué capa falla?** (a) El procesador tiene un error de diseño. (b) El contrato de `sort` olvida decir que se conservan los elementos. (c) El frontal traduce mal un `match`.
2. **Encuentra el hueco.** `fn find(items: &[u32], key: u32) -> Option<usize> ensures { (i : ℕ) → result ≡ Some i → item_at items.now i ≡ Some key }`. ¿Qué función inútil lo cumple?
3. **Leer un veredicto.** Al verificar un programa se imprime un axioma con el contrato de una función de C. ¿Qué haces antes de fiarte?

## Solucionario

1. (a) El modelo. (b) El enunciado. (c) Las herramientas.
2. La que devuelve siempre `None`. Falta la otra mitad: que si devuelve `None`, la clave no está.
3. Leer ese contrato y comprobar, con la documentación de C, que es cierto para **todas** las entradas y desde cualquier hilo.

---
title: Hilos y entrada y salida
subtitle: Contratos sobre lo que pasa a la vez y lo que sale fuera
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Una función que suma no depende de nadie. Un programa de verdad, sí: lee lo que escribe el usuario, guarda en un disco que se llena y reparte trabajo entre varios hilos que avanzan cada uno a su ritmo.

## La pregunta

¿Se puede prometer algo cuando el resultado depende del exterior o del orden en que avancen los hilos?

## La idea

Sí, si se elige bien de qué se habla:

- Para la **entrada y salida**, el contrato habla del **historial** de llamadas al sistema.
- Para los **hilos**, cada candado protege unos datos, y se demuestra que nadie espera para siempre.

## Construcción

### 1 · Copiar la entrada en la salida

`cat` es el programa que copia lo que lee. Parece trivial y tiene una trampa: `write` puede escribir **solo una parte** de lo que se le da. Quien lo ignora pierde datos, y solo de vez en cuando, que es la peor manera de fallar.

:::{tip} Predice
Si se pide escribir 4 bytes y el sistema acepta 3, ¿qué hay que hacer con el que falta?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/13-hilos-es-1.json"}
```

*El código es del repositorio oficial: [`tests/programs/cat`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/cat/src/main.rt).*

Hay tres cláusulas nuevas:

| Cláusula | Habla de |
|---|---|
| `requires io { P }` | lo que este programa había hecho antes de la llamada, `io.old` |
| `always io { P }` | el historial tras **cada** llamada al sistema, `io.log` |
| `ensures io { P }` | el historial al volver, `io.new` |

La que marca la diferencia es `always io`. Un `cat` puede no acabar nunca, porque la entrada puede no acabar nunca. Una promesa que solo valiera al final no diría nada de él.

`Behind`, `Copying` y `HasFailed` no son palabras de Rattle: están definidas en `specs/`. `Copying` dice que la salida es un principio de la entrada y que va, como mucho, 4096 bytes por detrás.

### 2 · Dos hilos y un candado

Un `Mutex` es un candado con datos dentro: para tocarlos hay que tenerlo cerrado para uno mismo. En Rattle, un `Mutex` corriente se usa sin demostrar nada. Garantiza que no hay dos escritores a la vez, pero no que no haya un **interbloqueo**: dos hilos, cada uno esperando el candado del otro.

Para descartarlo están los candados con **nivel**, `Mutex<T, Leveled>`:

:::{important} La regla de los niveles
Cada candado tiene un número. Se cierran siempre **del nivel más alto al más bajo**, y todos se sueltan.
:::

Si todos los hilos siguen la misma regla, nadie puede esperar en círculo: en un círculo de esperas alguien tendría que subir. Es un argumento de una línea, y es el que comprueba el demostrador.

Este es el corazón de un contador compartido:

```rust
while done < 50 {
    let mut guard = locked.lock();
    of_locked = guard.add_one(of_locked);
    guard.unlock();

    of_atomic = atomic.add_one(of_atomic);
    done += 1;
}
```

*Del repositorio oficial: [`tests/programs/counter`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/counter/src/main.rt).*

Dos hilos cuentan hasta 50, cada uno en un contador con candado y en otro atómico. El `main` promete `result ≡ 200`: no se pierde ninguna cuenta y ningún hilo espera para siempre.

### 3 · Total o hablador

:::{warning} No se pueden tener las dos cosas
Rattle solo demuestra que no hay interbloqueo si el `main` es `#[total]`. Y un `main` total no puede leer ni escribir, porque el sistema puede hacer esperar. Su única salida es el código con el que termina.
:::

Es un límite de lo que hoy se puede expresar, y sus autores lo tienen en la lista de preguntas abiertas.

::::{div}
:class: afondo
### 4 · `async`, cancelar y anclar

Rattle tiene `async` y `await`. Un futuro se puede soltar a medias, y hay una cláusula para decir en qué estado queda todo si pasa: `canceled { n.new ≡ n.old }` promete que cancelar no deja rastro.

Los futuros no se pueden mover de sitio una vez empezados. En Rust eso se expresa con el tipo `Pin`. En Rattle, **anclar** es parte del lenguaje: hay referencias `&pin mut`.

### 5 · Qué es un nivel, visto de cerca

El nivel es un argumento **fantasma**: se escribe en `proofs/Invariants.antt` y no llega al programa.

```antt
abbrev pub count_on_two_threads {𝓁} : (generics : _) → count_on_two_threads-given {𝓁} generics
count_on_two_threads _ = record { with_level-locked-ghosts = record { level = some 0 } }
```

El invariante de los hilos usa además **partes**: cada hilo tiene un justificante, que solo existe en la demostración, de cuánto ha sumado él. Sumando los dos justificantes sale el total. Es una técnica de la lógica de separación, la misma que se usa para razonar con punteros.
::::

## Conexiones

- En el libro de Python, un programa con entrada y salida se prueba dándole un fichero de ejemplo. Aquí se enuncia qué relación tiene la salida con la entrada, sea cual sea.
- La regla de los niveles es un **orden**, y que no haya círculos es la misma idea que un grafo sin ciclos.

## La grieta

Llevamos trece capítulos diciendo «está demostrado». ¿Demostrado por quién, sobre qué y suponiendo qué? La respuesta honrada ocupa un capítulo: [En qué hay que confiar](14-confianza.md).

## Ejercicios

1. **Una escritura corta.** Escribe en pseudocódigo un `write_all` equivocado, el que se olvida de la parte que falta. ¿Qué cláusula lo descubre?
2. **Niveles.** Tres candados con niveles 5, 3 y 1. ¿Qué órdenes de cierre valen? (a) 5, 1. (b) 3, 5. (c) 5, 3, 1. (d) 1.
3. **El círculo.** El hilo 1 tiene el candado A y espera el B. El hilo 2 tiene el B y espera el A. Demuestra que alguno ha incumplido la regla.

## Solucionario

1. `write(bytes); return Ok(())`. Lo descubre `ensures io`: al volver tendría que cumplirse `Behind io.new []`, «no queda nada pendiente», y queda lo que no se escribió.
2. Valen (a), (c) y (d). La (b) sube de 3 a 5.
3. Si el hilo 1 cumple la regla, el nivel de A es mayor que el de B. Si la cumple el 2, el de B es mayor que el de A. Las dos cosas a la vez son imposibles.

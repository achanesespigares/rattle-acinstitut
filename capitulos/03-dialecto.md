---
title: Empezar sin demostraciones
subtitle: El dialecto de Rust, una línea que cambia las reglas
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Tienes un programa de Rust que ya funciona. Cuenta las palabras de un texto. Esta es la parte que limpia cada palabra:

```rust
fn normalize(word: &str) -> String {
    word.chars()
        .filter(|c| c.is_alphabetic())
        .collect::<String>()
        .to_lowercase()
}
```

## La pregunta

¿Hay que reescribirlo entero, con contratos, para llevarlo a Rattle?

## La idea

No. Basta con una línea al principio del fichero:

```rust
#![dialect(Rust)]
```

En este **dialecto** las operaciones se comportan como en un programa de desarrollo de Rust: si algo va mal, el programa se detiene. Y el compilador demuestra, casi siempre sin que escribas nada, que el programa es **seguro**.

## Construcción

### 1 · Un programa de verdad

El repositorio trae una colección de programas corrientes, `tests/first_programs`, a los que solo se les ha añadido esa línea. Este fragmento es del que cuenta palabras:

```rust
#![dialect(Rust)]

#[derive(Debug)]
struct WordCount {
    word: String,
    count: usize,
}

fn count_words(words: &[String]) -> Vec<WordCount> {
    let mut counts: Vec<WordCount> = Vec::new();
    for word in words {
        match counts.iter_mut().find(|entry| entry.word == *word) {
            Some(entry) => entry.count += 1,
            None => counts.push(WordCount {
                word: word.clone(),
                count: 1,
            }),
        }
    }
    counts
}
```

*Del repositorio oficial: [`tests/first_programs/word_frequency`](https://github.com/anthropics/rattle/blob/main/rattle/tests/first_programs/word_frequency/src/main.rt).*

Con el texto que lleva dentro, la salida del programa empieza así:

```
Words: 31
Sentences: 4
Average word length: 3.94
Longest word: lighthouse
```

El mismo fichero, sin la primera línea y compilado con Rust, da exactamente la misma salida.

### 2 · Qué se ha demostrado, y qué no

:::{important} Seguro no es correcto
En el dialecto, el veredicto dice que el programa no hace nada indefinido con la memoria. No dice que cuente bien. Puede entrar en pánico, no terminar o escribir un resultado equivocado.
:::

De los programas de esa carpeta, seis terminan en pánico, y están verificados igual. No es una contradicción: detenerse a tiempo es seguro.

### 3 · Las dos formas de escribir

| | Dialecto de Rust | Rattle |
|---|---|---|
| `a + b` que desborda | el programa se detiene | hay que demostrar que no pasa |
| `a[i]` fuera de rango | el programa se detiene | hay que demostrar que no pasa |
| `f64` | puede ser NaN | hay que demostrar que no lo es |
| un valor que sale de su ámbito | se destruye | hay que decirlo con `Drop` (capítulo 12) |
| contratos | se pueden añadir en un `.rt` | se pueden añadir |

Los dos dialectos pueden llamarse entre sí. Así, un proyecto puede empezar entero en el dialecto y pasar a Rattle la parte que más importe.

### 4 · `.rs` y `.rt`

Un fichero `.rs` está en el dialecto sin necesidad de decirlo, pero en él no se pueden escribir contratos. Para añadir el primero, se cambia la extensión a `.rt` y se pone el atributo arriba.

::::{div}
:class: afondo
### 5 · El precio de detenerse

En el dialecto, cada suma lleva una comprobación, como en un programa de desarrollo de Rust. En Rattle no lleva ninguna, porque hay una demostración de que sobra. El contrato no es solo una garantía: también permite un código más rápido sin perder seguridad.

Los autores lo ilustran con su descompresor de zlib, demostrado de principio a fin. En sus medidas, que llaman preliminares, descomprime ficheros completos alrededor de 1,5 veces más rápido que libdeflate, la biblioteca sin verificar más rápida de su comparación.
::::

## Conexiones

- Con `#![dialect(Rust)]` se pisa el primer peldaño de la escalera del capítulo 1: seguridad de memoria.
- En Python pasa algo parecido: `lista[10]` fuera de rango detiene el programa con un `IndexError`. Es seguro, y también es un fallo que ve el usuario.

## La grieta

Sabemos que el programa no hará nada peligroso. Queremos saber que hará lo que debe. Para eso hay que decir qué es «lo que debe», con precisión y donde el compilador lo lea: [Contratos](04-contratos.md).

## Ejercicios

1. **¿Seguro o correcto?** Una función `max` del dialecto devuelve siempre 0. ¿La acepta el compilador?
2. **Dónde se detiene.** En el dialecto, ¿qué hace `let v = [1, 2, 3]; v[i]` cuando `i` vale 3? ¿Y en Rattle?
3. **El orden de migración.** Un programa lee un fichero, calcula una nómina y la imprime. ¿Qué parte pasarías antes a Rattle con contratos?

## Solucionario

1. Sí. Es segura: no toca memoria que no deba. Que sea incorrecta no se ve, porque nadie ha dicho qué tenía que hacer.
2. En el dialecto se detiene al ejecutarse, porque los índices válidos son 0, 1 y 2. En Rattle no llega a compilarse mientras no se demuestre que `i` es menor que 3.
3. El cálculo: es donde un error cuesta más, no depende del exterior y se puede enunciar con claridad qué debe devolver.

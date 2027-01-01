---
title: Qué es Rattle y qué no es
subtitle: De comprobar casos a demostrar para todos
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Has escrito una función que calcula el punto medio entre dos números. La pruebas con 2 y 8, y da 5. La pruebas con 10 y 20, y da 15. Funciona.

Esto es lo que hace en Rust, con números de 8 bits:

```rust
fn middle(low: u8, high: u8) -> u8 {
    (low + high) / 2
}
```

Con 100 y 200, el programa de desarrollo se detiene con un error: `attempt to add with overflow`. Y el programa optimizado, el que se entrega, no se detiene. Devuelve **22**, porque 100 + 200 = 300 no cabe en 8 bits y se queda en 44.

## La pregunta

Probar enseña que un programa funciona en los casos probados. ¿Se puede saber que funciona en **todos**, antes de ejecutarlo ni una vez?

## La idea

Sí: demostrándolo, como un teorema. Rattle es un lenguaje parecido a Rust en el que cada función lleva un **contrato** (lo que pide y lo que promete), y el compilador no entrega el ejecutable hasta que hay una demostración de que el contrato se cumple.

:::{important} Dos lenguajes en uno
El **programa** se escribe en Rattle, con la sintaxis de Rust. Las **demostraciones** se escriben en **AnTT**, un demostrador de la familia de Agda y de Lean. El contrato es la frontera: está en el programa, pero su texto es AnTT.
:::

## Construcción

### 1 · Del texto al ejecutable

```{figure} ../estilo/mapa-camino.svg
:alt: El fichero punto rt pasa por el frontal del compilador y se convierte en MIR. AnTT demuestra que MIR cumple el contrato. El generador de código, también demostrado, lo convierte en un ejecutable x86.
:width: 100%

El camino de un programa. En vino, lo que cubren las demostraciones; en gris, el paso que no está demostrado. En él hay que confiar, y también en AnTT, que comprueba las demostraciones (capítulo 14).
```

- El **frontal** lee tu fichero `.rt` y lo traduce a **MIR**, un lenguaje intermedio más sencillo y con un significado matemático definido.
- El compilador convierte cada contrato en una lista de **metas** sobre ese MIR.
- **AnTT** comprueba las demostraciones de esas metas. Unas las genera el compilador, otras las encuentra una táctica automática y otras las escribes tú.
- El **generador de código** convierte MIR en un ejecutable de Linux. También está demostrado: conserva el significado del programa.

Por eso se dice que la garantía llega «hasta los bytes»: no habla solo del código fuente, sino del ejecutable que corre en el procesador.

### 2 · Qué puede garantizar

Hay una escalera, y cada función elige su peldaño:

1. **Seguridad de memoria.** Es lo mínimo y no hay que pedirlo: un programa verificado no lee fuera de sus datos ni usa memoria liberada.
2. **No entra en pánico.** Con `#[never_panics]`.
3. **Termina.** Con `#[total]`, que además incluye lo anterior.
4. **Hace lo que debe.** Con `ensures`, tan preciso como quieras.

### 3 · Qué no es

- **No está listo para producción.** El repositorio dice que es un avance de investigación, sin mantenimiento, que no acepta contribuciones y que no ha pasado una auditoría de seguridad. Enumera él mismo fallos conocidos.
- **No es multiplataforma.** Solo genera ejecutables para Linux en procesadores x86-64.
- **No es Rust.** Un programa de Rust corriente suele servir de punto de partida, pero hay diferencias que importan, y son el tema de los capítulos 3, 5 y 12.
- **No es el Rattle de R.** Hay un paquete de minería de datos para R que se llama igual. No tienen nada que ver.

::::{div}
:class: afondo
### 4 · Por qué ahora

La verificación formal no es nueva. CompCert, un compilador de C demostrado, es de los años 2000, y RustBelt, de 2018, dio las bases para razonar sobre Rust. Lo caro siempre ha sido **escribir las demostraciones**: suelen ocupar mucho más que el programa.

La apuesta de los autores de Rattle es que ese coste está cambiando. Si un modelo de lenguaje escribe el programa y también la demostración, un comprobador pequeño y mecánico puede decir si la demostración vale. No hace falta fiarse de quien la escribió, sea persona o máquina. Lo que sí hay que leer con cuidado es el **contrato**, porque dice qué se ha demostrado.

El libro de Lean termina con una idea parecida: Lean no adivina teoremas, comprueba los que alguien sabe demostrar. Y comprobar una demostración es mucho más fácil que encontrarla.
::::

## Conexiones

- El libro de **Lean 4** demuestra teoremas de matemáticas. Aquí el teorema habla de un programa que luego se ejecuta.
- En los de **Python** y **R**, una función se comprueba con `assert` o con tests. Un contrato se parece a un `assert` que se comprueba para todas las entradas a la vez, y que no cuesta tiempo de ejecución.

## La grieta

Todo esto suena bien sobre el papel. ¿Qué hace falta para tenerlo en un ordenador, y cómo es por dentro un proyecto de Rattle? Lo vemos en [Instalarlo y compilar un crate](02-instalar.md).

## Ejercicios

1. **Casos que engañan.** Con `u8` y `low = 100`, ¿cuál es el `high` más pequeño con el que `(low + high) / 2` da un resultado equivocado?
2. **Cuántas pruebas.** ¿Cuántas llamadas distintas admite una función con dos parámetros `u8`? ¿Y con dos `u64`? ¿Qué dice eso de probar todos los casos?
3. **El peldaño justo.** Di qué peldaño de la escalera necesita cada frase: «no se cuelga», «ordena la lista», «no corrompe la memoria».

## Solucionario

1. `high = 156`: 100 + 156 = 256, el primer número que no cabe. Con 155, la suma es 255 y todavía cabe.
2. Con dos `u8`, 256 · 256 = 65 536: se pueden probar todas. Con dos `u64`, 2¹²⁸, unos 3,4 · 10³⁸: a mil millones por segundo, harían falta unos 10²² años.
3. «No se cuelga» es terminar: `#[total]`. «Ordena la lista» es corrección: `ensures`. «No corrompe la memoria» es el mínimo, que viene sin pedirlo.

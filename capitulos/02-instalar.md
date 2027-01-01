---
title: Instalarlo y compilar un crate
subtitle: Lo que pide, las carpetas y el ciclo de trabajo
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

En los otros libros de la colección bastaba con abrir el navegador o instalar un programa. Con Rattle no hay todavía un instalador ni una página donde probarlo: se compila desde su código.

## La pregunta

¿Qué máquina hace falta, qué se instala y dónde va cada fichero?

## La idea

Un proyecto de Rattle separa en carpetas lo que **corre** (`src/`), lo que se **promete** (`specs/`) y lo que lo **demuestra** (`proofs/`). Quien quiera usar tu código lee las dos primeras. La tercera la lee AnTT.

## Construcción

### 1 · La máquina

| Para… | Hace falta |
|---|---|
| usar un compilador ya construido | Linux x86-64 con AVX2, 16 GiB de memoria, unos 10 GB de disco, `gcc` y Bazelisk instalado con el nombre `bazel` |
| construir el compilador | Lo anterior, `rustup`, 32 GiB de memoria y entre cuatro y seis horas con 12 núcleos |

En un Mac o en Windows hace falta una máquina Linux x86-64: un servidor o una instancia en la nube. En un Mac con Apple Silicon, una máquina virtual emularía el procesador y sería muy lenta.

```sh
git clone https://github.com/anthropics/rattle
cd rattle/rattle
(cd ../antt && rustup target add x86_64-unknown-linux-musl)
./bootstrap.sh          # de cuatro a seis horas; puede pasar una hora sin escribir nada
```

El resultado queda en `build/rattle`. Para ver que funciona:

```sh
echo hola | bazel run //tests/programs/cat
```

Esa orden demuestra un programa que copia su entrada y luego lo ejecuta. La primera vez comprueba también la lógica y la biblioteca estándar, unos 5 minutos con 12 núcleos.

:::{tip} Lo que sí funciona en un portátil
**AnTT**, el demostrador, se compila aparte y no necesita tanto: unos 15 minutos y 9 GiB, según sus autores. Con él puedes escribir y comprobar especificaciones y lemas, que es buena parte del trabajo de los capítulos 6, 8 y 10:

```sh
cd rattle/antt
cargo build --release -p antt
```

Así se han comprobado los bloques de AnTT de este libro, menos los que necesitan el compilador de Rattle. Sus autores solo han probado AnTT a fondo en Linux x86-64.
:::

### 2 · Las carpetas de un crate

Un **crate** es la unidad de compilación, como en Rust: una biblioteca o un programa.

```
sift/
├── BUILD.bazel          la regla que lo construye
├── src/
│   └── lib.rt           el código y sus contratos
├── specs/
│   └── Lib.antt         las definiciones que usan los contratos
└── proofs/
    ├── Invariants.antt  los invariantes de los bucles
    └── Lib.antt         las demostraciones
```

La regla dice el nombre y las dependencias:

```python
load("@rattle//bazel:rules.bzl", "rattle_library")

rattle_library(name = "sift", deps = ["@rattle//library/std"])
```

El nombre de la regla es el del crate. Su raíz es `src/lib.rt` si es una biblioteca y `src/main.rt` si es un programa, que usa `rattle_binary`.

### 3 · El ciclo de trabajo

```sh
bazel run //sift:sift.dev                    # comprueba lo que ha cambiado
bazel run //sift:sift.dev -- --only small    # solo lo que empieza por «small»
bazel build //sift                           # comprueba el crate entero: el veredicto
```

1. Escribes la especificación, el código y su contrato.
2. Con `.dev` ves las metas abiertas, cada una con lo que se sabe en ese punto.
3. Las vas cerrando.
4. Cuando `bazel build` termina sin error, está demostrado. Si todo va bien, no escribe nada sobre las demostraciones.

:::{warning} Sin demostraciones no hay red
`rattle build --unproved` y `proved = False` se saltan las demostraciones, y sirven para probar deprisa. Pero entonces no se garantiza **nada**. En Rattle las operaciones no llevan comprobaciones, así que incluso el código seguro puede corromper la memoria. En Rust eso no pasa.
:::

::::{div}
:class: afondo
### 4 · El huevo y la gallina

El compilador de Rattle está escrito en Rattle. ¿Quién compila el primero? AnTT, que además de comprobar demostraciones sabe ejecutar programas. `bootstrap.sh` sigue seis etapas:

| Etapa | La construye | Resultado |
|---|---|---|
| 0 | Cargo | AnTT |
| 1 | AnTT | Un compilador lento, sin demostrador |
| 2 | La etapa 1 | El compilador completo |
| 3 | La etapa 2 | Una versión de desarrollo, lo bastante rápida para ejecutar el optimizador |
| 4 | La etapa 3 | Una versión optimizada |
| 5 | La etapa 4 | Otra versión optimizada, idéntica **byte a byte** a la anterior |

Que las dos últimas coincidan es una buena señal: el compilador, compilado por sí mismo, se reproduce exactamente.
::::

## Conexiones

- `src/`, `specs/` y `proofs/` son los dos mundos del visualizador, con el contrato en medio.
- La separación recuerda a la de un libro de texto: enunciado, demostración y ejercicio resuelto no van mezclados.

## La grieta

Escribir contratos y demostraciones desde el primer día es mucho. ¿Se puede empezar con un programa corriente y obtener ya alguna garantía? Lo vemos en [Empezar sin demostraciones](03-dialecto.md).

## Ejercicios

1. **Cada cosa en su sitio.** ¿En qué carpeta va cada texto: una función `fn`, el invariante de un bucle, la definición matemática de «suma de una lista»?
2. **Qué leer.** Un compañero te pasa un crate verificado. ¿Qué lees para saber qué hace? ¿Qué puedes no leer?
3. **Una orden.** Escribe la orden que comprueba solo las funciones que empiezan por `find` del crate `sift`.

## Solucionario

1. La función, en `src/`. El invariante, en `proofs/Invariants.antt`. La definición, en `specs/`.
2. Los contratos, `specs/`, lo que importen y el fichero de Bazel, donde se ven los axiomas y los módulos sin demostrar. Puedes no leer `proofs/`: lo comprueba AnTT.
3. `bazel run //sift:sift.dev -- --only find`.

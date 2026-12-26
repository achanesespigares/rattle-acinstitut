---
title: Mirar y ver · Rattle
subtitle: cómo piensa tu código
---

Un libro-guía para aprender Rattle viendo a la vez los dos mundos en los que vive cada programa: lo que **corre**, con una entrada concreta, y lo que **se demuestra**, para todas. Está hecho con el método de la colección. Cada idea parte de una situación conocida, se construye con código y se comprueba visualizando cada paso.

**Rattle** es un lenguaje parecido a Rust que Anthropic publicó el 17 de diciembre de 2026 como avance de investigación. Cada función lleva un contrato, y el compilador no entrega el ejecutable hasta que está demostrado que se cumple. Es el hermano natural del libro de Lean 4: allí se demuestran teoremas; aquí, programas que luego se ejecutan.

```{figure} estilo/mapa-libro.svg
:alt: Mapa del libro. A la izquierda, lo que corre; a la derecha, lo que se demuestra; en medio, el contrato, que los une. Debajo, el proyecto de la búsqueda binaria, que usa todo.
:width: 100%

El libro de un vistazo. Los números son los capítulos.
```

## Un libro, dos rutas

- La **ruta base** es la que sigue todo el mundo: la idea con un ejemplo hecho, el programa visualizado paso a paso y los ejercicios.
- Los apartados **A fondo** llevan una cápsula negra. Cuentan cómo funciona Rattle por dentro. Se pueden saltar sin perder el hilo.

La elección se recuerda en todo el libro, y puedes cambiarla cuando quieras.

```{anywidget} ./widgets/rutas.mjs
{}
```

## Los capítulos

Empieza por [Cómo leer este libro](capitulos/00-como-leer.md).

| Parte | Capítulos |
|---|---|
| I · Primeros pasos | [Qué es Rattle y qué no es](capitulos/01-que-es.md) · [Instalarlo y compilar un crate](capitulos/02-instalar.md) · [Empezar sin demostraciones](capitulos/03-dialecto.md) |
| II · Contratos | [Contratos](capitulos/04-contratos.md) · [Operadores que piden una demostración](capitulos/05-operadores.md) · [Escribir especificaciones](capitulos/06-especificaciones.md) · [Referencias: antes y después](capitulos/07-referencias.md) |
| III · Demostrar | [Leer una meta](capitulos/08-metas.md) · [Bucles: invariante y medida](capitulos/09-bucles.md) · [Inducción](capitulos/10-induccion.md) · [Invariantes de tipo y modelos](capitulos/11-invariantes.md) |
| IV · Rattle por dentro | [Tipos lineales y pánico](capitulos/12-lineales.md) · [Hilos y entrada y salida](capitulos/13-hilos-es.md) · [En qué hay que confiar](capitulos/14-confianza.md) |
| Proyecto | [La búsqueda binaria](capitulos/15-proyecto.md) |
| Para tener al lado | [Chuleta](capitulos/16-chuleta.md) · [Qué está comprobado y cómo](capitulos/17-comprobaciones.md) |

:::{warning} Un lenguaje de días
Rattle no está pensado para producción: sus autores avisan de que no tiene mantenimiento ni auditoría de seguridad, y de que tiene fallos conocidos. Este libro sirve para aprender las ideas, que son más duraderas que la sintaxis.
:::

:::{note} Cómo citar este libro
Chanes Espigares, A. (2026). *Mirar y ver · Rattle · cómo piensa tu código* (versión 0.1.0). AC Institut. [https://doi.org/10.5281/zenodo.25641620](https://zenodo.org/records/25641620)

Esa versión está guardada en Zenodo y no cambia. Para recomendar el libro, usa [https://doi.org/10.5281/zenodo.25641619](https://zenodo.org/records/25641619), que lleva siempre a la última.
:::

:::{note} Licencia
Texto, diagramas y diseño: [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/deed.es) © Antonio Chanes Espigares. Además, los programas y las demostraciones de ejemplo escritos para el libro pueden copiarse, modificarse y compartirse libremente para aprender o enseñar. El código citado del repositorio de Rattle es © 2026 Anthropic PBC, con licencia Apache 2.0. Este libro es independiente: no lo ha hecho ni revisado Anthropic.
:::

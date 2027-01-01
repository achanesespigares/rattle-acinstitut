---
title: Cómo leer este libro
subtitle: Dos mundos en la misma página, y qué está comprobado
---

```{anywidget} ../widgets/rutas.mjs
{}
```

Un programa de Rattle vive en dos mundos a la vez. En uno, **corre**: recibe un 21 y devuelve un 42. En el otro, **se demuestra**: se razona sobre lo que hará con cualquier entrada, sin ejecutarlo. Los dos mundos comparten el mismo texto, y casi toda la dificultad de aprender Rattle está en saber en cuál se está en cada línea.

Por eso el visualizador de este libro enseña los dos a la vez.

## El visualizador

:::{tip} Predice
Si `n` es un `u8` y vale 21, ¿qué hay que saber de `n` para que `n + n` no desborde nunca?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/00-como-leer-1.json"}
```

- **Paso ▶** y **◀** avanzan y retroceden, también con las flechas del teclado. **Modo predicción** tapa los paneles hasta que lo hayas pensado. **Proyectar** lo pone a pantalla completa.
- En el programa, la línea del paso va resaltada. Debajo, una frase cuenta qué pasa en ella.
- **Lo que corre** enseña los valores, con una entrada concreta. Las líneas del contrato no se ejecutan, y el panel lo dice.
- **Lo que se demuestra** enseña lo que se sabe en ese punto y lo que falta. Un hecho nuevo aparece en verde. Una meta abierta va en ámbar, pasa a verde cuando se demuestra y va en rojo si es falsa.

## El recorrido de cada capítulo

Es el mismo de toda la colección: un **punto de partida** conocido, la **pregunta** que lo generaliza, la **idea** que lo sostiene, la **construcción** con código, las **conexiones** y una **grieta** que lleva al capítulo siguiente. Los ejercicios van detrás, y el solucionario, al final.

Lo que no es imprescindible va en apartados **A fondo**, con su cápsula negra. El interruptor de arriba los oculta.

## Lo que necesitas saber antes

Programar un poco en cualquier lenguaje. Ayuda haber visto Rust, porque Rattle se le parece mucho, pero cada idea de Rust se explica cuando aparece. Ayuda también el libro de Lean 4 de esta colección, sobre todo para la parte III.

## Qué está comprobado y qué no

Rattle se publicó el 17 de diciembre de 2026 como avance de investigación. Compilarlo desde el código pide una máquina con 32 GiB de memoria y varias horas, así que este libro distingue tres cosas:

| El código… | Está comprobado así |
|---|---|
| copiado del repositorio oficial | Se cita el fichero. Es código de sus autores, tal como está publicado. |
| en AnTT, el lenguaje de las demostraciones | Se ha pasado por el demostrador AnTT, compilado desde el repositorio oficial, menos los bloques que necesitan el compilador de Rattle. |
| en Rattle, escrito para el libro | Sigue la guía oficial y su resultado se ha comprobado, en la mayoría de los casos, con la versión equivalente en Rust. **No** ha pasado por el compilador de Rattle. |

En los visualizadores, los valores salen de simular el programa. Las metas siguen las reglas de la guía oficial y están escritas para leerse: el compilador las imprime con otro formato, que verás en el capítulo 8. La lista completa está en [Qué está comprobado y cómo](17-comprobaciones.md).

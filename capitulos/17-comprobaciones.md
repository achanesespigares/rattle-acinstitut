---
title: Qué está comprobado y cómo
subtitle: La procedencia de cada bloque de código
---

Este libro habla de demostrar, así que tiene que decir qué ha demostrado y qué no.

## Las versiones

Todo se refiere al repositorio [anthropics/rattle](https://github.com/anthropics/rattle), con la revisión `3237c14` del 17 de diciembre de 2026, leída el 22 de diciembre. Es un avance de investigación: la sintaxis de los contratos, según su propia documentación, todavía está cambiando.

## Lo que ha pasado por AnTT

AnTT se compiló desde esa revisión. Con él se han comprobado los siete ficheros de `herramientas/antt/src`, con las definiciones, los lemas y las soluciones de los capítulos 4, 5, 6, 8, 9, 10, 11 y 15: **48 declaraciones aceptadas y ninguna rechazada**.

Los paneles de los visualizadores de los capítulos 8 y 10, marcados «salida real», son lo que contesta AnTT a cada versión de la demostración. Se han recortado las aclaraciones largas, y «calculado» traduce `computed`.

Los bloques de AnTT que hablan de metas generadas por el compilador (los que mencionan `needs`, `given` o `known`) no se pueden comprobar sin él. Son del repositorio oficial, salvo el `Invariants.antt` del capítulo 15 y la línea con `ruleset` del capítulo 10, que siguen su modelo.

## Lo que ha pasado por Rust

La mayoría de los programas propios del libro tienen una versión en Rust corriente en `herramientas/rust/programas.rs`, y sus resultados coinciden con los del texto. Faltan cuatro: `add`, `capped_sum`, el `next` de `Even` y el `max` que devuelve 255. `middle` se ha probado con todas las parejas permitidas de `u8`. La versión que desborda se detiene en modo de desarrollo y devuelve 22 en modo optimizado, como dice el capítulo 1.

El programa del repositorio que cita el capítulo 3, sin su primera línea, compila con Rust y escribe exactamente la salida que sus autores guardan junto a él.

## Lo que no se ha comprobado

**Ningún programa en Rattle escrito para este libro se ha compilado con `rattle`.** Construir el compilador pide 32 GiB de memoria y entre cuatro y seis horas con 12 núcleos, y la máquina en la que se preparó el libro no llegaba. Son estos:

| Capítulo | Código propio |
|---|---|
| 0 y 4 | `double`, el `max` que devuelve 255 |
| 5 | `middle` en sus dos versiones, `add`, `capped_sum` |
| 7 | `add_one` y `eight` |
| 11 | el método `next` de `Even` |
| 12 | `Ticket` |
| 15 | `search` |

Siguen la guía y los ejemplos oficiales, pero puede haber detalles que el compilador pida de otra manera. Si tienes una máquina adecuada, son un buen primer ejercicio.

En los visualizadores, la columna «Lo que corre» sale de simular el programa. La columna «Lo que se demuestra» aplica las reglas de la guía oficial, con nombres puestos para leerse. No es la salida del compilador.

## Cómo repetirlo

Las órdenes se dan desde la carpeta del repositorio de este libro. La segunda línea vuelve a la revisión con la que se hizo el libro:

```sh
git clone https://github.com/anthropics/rattle
git -C rattle checkout 3237c14
(cd rattle/antt && cargo build --release -p antt)
export ANTT=$PWD/rattle/antt
sh herramientas/comprobar.sh        # AnTT y Rust
python3 herramientas/pasos.py       # los visualizadores
python3 herramientas/trazar.py      # los paneles con la salida real
```

## Fuentes

- [Guía de Rattle](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md) y [referencia](https://github.com/anthropics/rattle/blob/main/rattle/docs/REFERENCE.md)
- [Modelo de amenazas](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md)
- [Introducción a AnTT](https://github.com/anthropics/rattle/blob/main/antt/docs/primer.md)
- [Skill de Rattle](https://github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md), escrita para agentes y muy útil para personas

El código citado del repositorio es © 2026 Anthropic PBC, con licencia [Apache 2.0](https://github.com/anthropics/rattle/blob/main/LICENSE).

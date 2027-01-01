# Erratas del original en español

**Corregidas en el español el 1·I·2027, con el sí de Tony.** Esta es la lista de lo que vieron los cuatro revisores y el último lector de la edición en inglés al comprobar cada afirmación; se guarda como registro. Un revisor que no las había escrito comprobó las frases nuevas, y de ahí salieron más arreglos, en los dos idiomas: el pie de la figura del capítulo 1, el ejercicio 2 del 9, la definición y la caracterización del 6, las ramas con lema del 15 y `Even` sin `Drop` del 11.

## Las que más importan

- `capitulos/09-bucles.md`, ejercicio 2. «Sí es invariante» no cuadra con la definición del propio capítulo. `count ≤ length readings` es verdad en todas las vueltas, pero sola no se conserva: con una lista de longitud 1, `count = 1` y `x` por encima del límite, vale al empezar la vuelta (1 ≤ 1) y no al acabarla (2 ≤ 1).
  Propuesta: «Es verdad en todas las vueltas: nunca se cuentan más de los que hay. Pero así, sola, no se conserva: si `count` ya fuera igual a la longitud, sumar 1 la rompería. Hay que decir también cuántas quedan, como en la segunda parte de nuestro invariante. Y tampoco basta para la promesa: la cumple un programa que devuelva siempre 0.»
- `capitulos/09-bucles.md`, ejercicio 4. Con `n = 0` el bucle no termina nunca, porque la mitad de 0 es 0; lo que no sabe nadie es qué pasa con los demás. Y «el bucle se puede escribir» vale en el dialecto de Rust: en Rattle, `3 * n + 1` pide demostrar que cabe.
  Propuesta: «Si `n` empieza en 0, no termina nunca, porque la mitad de 0 es 0. Y con los demás números, nadie sabe si termina siempre: es la conjetura de Collatz. Un número que bajara en cada vuelta la demostraría. El bucle se puede escribir en el dialecto de Rust, pero no en una función `#[total]`.»
- `capitulos/15-proyecto.md`, tabla de los cuatro errores. «La suma no cabe con listas enormes» es falso aquí: una lista de `u32` tiene como mucho 2⁶¹ elementos y un `usize` llega a 2⁶⁴ − 1, así que `low + high` cabe siempre. El fallo es real en Java, con índices de 32 bits.
  Propuesta: «Con los índices de Java, la suma no cabe si la lista es enorme. Aquí cabe siempre: ninguna lista es tan larga como para que desborde.»
- `capitulos/12-lineales.md` y `capitulos/16-chuleta.md`. «Un pánico va deshaciendo lo hecho»: un pánico de Rust sale de las llamadas pendientes y destruye sus valores, pero no deshace lo que el programa ya ha hecho (lo escrito, lo guardado).
  Propuesta: «En Rust, un pánico va saliendo de las llamadas pendientes y destruyendo sus valores por el camino.» En la chuleta: «un pánico sale de las llamadas y destruye sus valores».
- `capitulos/06-especificaciones.md`, apartado 5. «Hay dos maneras de decir lo mismo», y los ejemplos dicen cosas distintas: `above limit xs` cuenta elementos, y «no es menor que ninguno, y es uno de ellos» es el mayor. Con [3, 8, 5, 9] y límite 5 dan 2 y 9.
  Propuesta: «**Definir** el resultado: «es `largest xs`», con la función de los ejercicios.»
- `capitulos/07-referencias.md`, apartado 5. «RustHornBelt (2022) la llevó a Rust»: fue RustHorn, un trabajo anterior.
  Propuesta: «RustHorn la llevó a Rust, RustHornBelt (2022) demostró que también funciona cuando hay código `unsafe` por debajo, y la lógica de Rattle se apoya en ese trabajo.»
- `capitulos/03-dialecto.md`, La idea. «Se comportan como en Rust: si algo va mal, el programa se detiene» contradice el capítulo 1: el Rust optimizado no se detiene. Y «sin que escribas nada» es lo habitual, no siempre: la guía oficial avisa de que el compilador no sabe demostrar todo el código seguro.
  Propuesta: «En este **dialecto** las operaciones se comportan como en un programa de desarrollo de Rust: si algo va mal, el programa se detiene. Y el compilador demuestra solo, casi siempre sin que escribas nada, que el programa es **seguro**.»

## Lo que dice el libro de sus propias comprobaciones

- `capitulos/02-instalar.md`: «todos los bloques de AnTT de este libro» se han comprobado. El capítulo 17 dice que los que mencionan `needs`, `given` o `known` no se pueden comprobar sin el compilador. La tabla de `capitulos/00-como-leer.md` tampoco lo avisa.
- `capitulos/17-comprobaciones.md`: «Los dos programas del repositorio que cita el capítulo 3». Cita uno, `word_frequency`.
- `capitulos/17-comprobaciones.md`: «Los programas propios del libro tienen una versión en Rust corriente» en `programas.rs`. Faltan `add`, `capped_sum`, el `next` de `Even` y el `max` que devuelve 255.
- `capitulos/17-comprobaciones.md`, «Cómo repetirlo»: no dice que las órdenes se dan desde la carpeta del repositorio del libro, ni fija la revisión de Rattle (`git -C rattle checkout 3237c14`). En inglés se dice lo primero; lo segundo, igual.

## Menores

- `capitulos/01-que-es.md`, pie de la figura: en gris solo está el frontal, y también hay que confiar en AnTT, que va en vino (capítulo 14).
- `capitulos/01-que-es.md`, apartado 4: el libro de Lean no acaba con la idea de que comprobar es más fácil que encontrar, sino con que Lean no adivina teoremas.
- `capitulos/02-instalar.md`, etapa 3: no es «una versión rápida de construir». La documentación dice que es una compilación de desarrollo, lo bastante rápida para ejecutar el optimizador.
- `capitulos/03-dialecto.md`: «Cuenta las palabras de un texto:» va seguido de `normalize`, que no cuenta nada: limpia cada palabra. Y las cuatro líneas de la salida son solo el principio (después escribe las palabras más usadas y las que salen una vez).
- `capitulos/04-contratos.md`, apartado 4: «Y no es el máximo de nada» no es verdad si *x* o *y* valen 255. Propuesta: «Pero casi nunca es el máximo de *x* e *y*.»
- `capitulos/05-operadores.md`, apartado 2: «esas dos últimas metas» son la división y la suma, y la división no pide nada. El lema `medio` es la promesa `below_end`, y de él sale que la suma cabe.
- `capitulos/05-operadores.md`, solución 1: en `total / n`, con números con signo, también hay que demostrar que el cociente cabe (`i32::MIN / -1`).
- `capitulos/07-referencias.md`, La grieta: la etiqueta que se ha visto es `grind_qf`, no `grind`, que es otra táctica.
- `capitulos/08-metas.md`, La grieta: «Todos los programas hasta aquí iban de arriba abajo». El del capítulo 3 tiene un `for`.
- `capitulos/09-bucles.md`, apartado 3: del paso 2 solo se enseña una rama y no se dice que falta la otra (`se-conserva-no`).
- `capitulos/10-induccion.md`, La pregunta: «cada una tiene una longitud distinta». Hay muchas listas de la misma longitud.
- `capitulos/11-invariantes.md`, La grieta: `#[derive(Drop)]` no «ha aparecido varias veces»: una en el texto y otra en el visualizador.
- `capitulos/11-invariantes.md`, apartado 4: dice que el invariante no se conoce hasta que se toca un campo, y el visualizador lo enseña desde el principio. Lo correcto es el texto.
- `capitulos/14-confianza.md`, apartado 5: quien recomienda índices, `Slot` o las colecciones es la guía para agentes (`skills/rattle/SKILL.md`), no la guía.
- `capitulos/14-confianza.md`, Conexiones: «El libro de Lean termina con el núcleo y los axiomas». El núcleo es su capítulo 24 de 27.
- `capitulos/01-que-es.md`, ejercicio 1: pide «la pareja más pequeña», con `low` ya fijado en 100, y la solución da solo `high`.
- `capitulos/15-proyecto.md`, apartado 4: «Cada rama del bucle es un lema», y el primero (`at_start`) y el último (`not_there`) no son ramas. Y «los dos casos salen con `omega`», pero solo se enseña uno.
- `capitulos/15-proyecto.md`, ejercicio 2: pregunta «qué lema» y la solución da dos.
- `capitulos/16-chuleta.md`, `<<` `>>`: falta que el desplazamiento no sea negativo.
- `herramientas/trazar.py`, paso 2 de `10-induccion-1`: «0 + *s* = *s*» está al revés de lo que se ve en el panel, y ahí no hay ninguna *s*: pone `total ys`.
- `herramientas/antt/src/Induccion.antt`: el comentario de encima de `total-cero` habla de otro lema.
- `widgets/rutas.mjs`: con un solo apartado «A fondo» dice «los 1 apartados «A fondo» llevan». Pasa en los capítulos con uno. Se copia de `sql-acinstitut/widgets/rutas.mjs`.

## La web

- La cabecera de la web en español ensancha la página de 320 a 350 px, de 525 a 575 y de 640 a 870 (la inglesa cabe siempre). Mirado el 1·I·2027 con Chromium en la web construida aquí. El arreglo ya probado en otros libros está al final de `en/estilo-en.css`.

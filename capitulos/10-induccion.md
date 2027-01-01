---
title: Inducción
subtitle: El lema que la máquina no encuentra sola
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Sumar 3 + 8 + 5 + 9 de una vez da 25. Sumar 3 + 8 por un lado, 5 + 9 por otro y juntar los resultados también da 25. Con cualquier lista y cualquier corte pasa lo mismo. Lo sabemos todos, pero «lo sabemos todos» no es una demostración.

## La pregunta

¿Cómo se demuestra algo para **todas** las listas, si hay infinitas y pueden ser tan largas como se quiera?

## La idea

Toda lista es `[]` o es `x ∷ xs`, con `xs` más corta. Si se demuestra para `[]`, y se demuestra para `x ∷ xs` **suponiéndolo ya** para `xs`, queda demostrado para todas. Es la inducción.

:::{important} En AnTT, inducción es recursión
Una demostración por inducción se escribe como una función recursiva: un caso para `[]`, otro para `x ∷ xs`, y en el segundo se llama a sí misma con `xs`. Esa llamada **es** la hipótesis de inducción.
:::

## Construcción

### 1 · Sumar dos listas juntas

:::{tip} Predice
¿Qué contestará `omega` si se le pide directamente, sin separar casos?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/10-induccion-1.json"}
```

La demostración completa:

```antt
pub total-append : (xs ys : List ℕ) → total (xs ++ ys) ≡ total xs + total ys
total-append [] ys = omega
total-append (x ∷ xs) ys = omega (total-append xs ys)
```

Las tácticas **no hacen inducción**. Tú separas los casos y das la hipótesis, entre paréntesis. La táctica hace la cuenta.

### 2 · El mismo molde, otro lema

Contar los que pasan de un límite se reparte igual:

```antt
pub above-append : (limit : ℕ) (xs ys : List ℕ)
    → above limit (xs ++ ys) ≡ above limit xs + above limit ys
above-append limit [] ys = omega
above-append limit (x ∷ xs) ys = omega (above-append limit xs ys)
```

Y filtrar también, con una diferencia: el resultado es una lista, no un número. `omega` no sabe de listas. Hay que usar `grind` y darle una ley más, la asociativa de `++`:

```antt
pub below-append : (limit : ℕ) (xs ys : List ℕ)
    → below limit (xs ++ ys) ≡ below limit xs ++ below limit ys
below-append _ [] _ = refl
below-append limit (x ∷ xs) ys = grind (append_assoc, below-append limit xs ys)
```

*`below-append` es de la guía para agentes del repositorio oficial, [`skills/rattle`](https://github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md).*

### 3 · Una desigualdad

No todo son igualdades. Contar nunca da más que la longitud:

```antt
pub above-length : (limit : ℕ) (xs : List ℕ) → above limit xs ≤ length xs
above-length limit [] = omega
above-length limit (x ∷ xs) = grind (above-length limit xs)
```

### 4 · Usar el lema en un programa

Un lema demostrado en `proofs/Lib.antt` se añade a la táctica por defecto, y a partir de ahí lo usa ella:

```antt
pub ruleset default_tactic = (auto, append-nil, append_assoc, below-append)
```

El lema tiene que ser `pub` y estar escrito antes que esa línea.

### 5 · Cómo se busca

Cuando una meta no sale y es verdadera, casi siempre falta un lema sobre tus definiciones. Tres preguntas ayudan a dar con él:

1. ¿Qué función de `specs/` aparece en la meta?
2. ¿Sobre qué lista se define por recursión?
3. ¿Qué hace el programa con esa lista: añadir al final, partir, cambiar un elemento?

El lema dice cómo se lleva esa función con esa operación: «`total` de una lista a la que se añade…», «`above` de una lista partida…».

::::{div}
:class: afondo
### 6 · Por qué no puede llamarse a sí misma con lo mismo

`total-append xs ys = total-append xs ys` sería una «demostración» de cualquier cosa. AnTT la rechaza: la llamada tiene que ser sobre una **parte** del argumento, como `xs` dentro de `x ∷ xs`. Eso asegura que la recursión llega a `[]`.

Es la misma condición que la medida de un bucle, y por la misma razón: un argumento que da vueltas en círculo no demuestra nada.

### 7 · Bucle y recursión, la misma idea

El invariante del capítulo 9 y la inducción de este se parecen porque son lo mismo mirado desde dos lados. El bucle recorre la lista de izquierda a derecha y acumula. La definición recursiva la desmonta desde el principio. El invariante es el puente: «lo acumulado, más la definición aplicada al resto».
::::

## Conexiones

- En el libro de Lean, `induction` abre dos metas y pone nombre a la hipótesis. Aquí se escriben los dos casos a mano y la hipótesis es la llamada recursiva.
- La inducción sobre números es el mismo molde, con `zero` y `suc n` en lugar de `[]` y `x ∷ xs`.

## La grieta

Hasta ahora las condiciones iban en las funciones: cada una pide lo suyo. Pero hay propiedades que son de los **datos**: una fecha válida, una lista ordenada, un número par. ¿Hay que repetirlas en cada contrato? [Invariantes de tipo y modelos](11-invariantes.md).

## Ejercicios

1. **Con lápiz.** Demuestra en una hoja, sin AnTT, que `length (xs ++ ys) = length xs + length ys`. Señala dónde usas la hipótesis.
2. **Rellena.** Completa el segundo caso:
   ```antt
   pub below-length : (limit : ℕ) (xs : List ℕ) → length (below limit xs) ≤ length xs
   below-length limit [] = omega
   below-length limit (x ∷ xs) = grind (lengths, ?)
   ```
3. **¿Hace falta inducción?** Decide si estos enunciados la necesitan: (a) `total (0 ∷ xs) ≡ total xs`; (b) `total (xs ++ [ 0 ]) ≡ total xs`.

## Solucionario

1. Si `xs` es vacía, los dos lados son `length ys`. Si es `x ∷ xs`, a la izquierda queda 1 + `length (xs ++ ys)`, que **por hipótesis** es 1 + `length xs` + `length ys`. A la derecha, (1 + `length xs`) + `length ys`. Son iguales.
2. `below-length limit xs`, la llamada con la lista más corta. (`lengths` es un paquete de leyes sobre longitudes.)
3. (a) No: `total (0 ∷ xs)` se calcula y da `0 + total xs`. (b) Sí, porque el 0 está al final y la definición empieza por el principio. O se usa `total-append`, que ya lleva la inducción dentro.

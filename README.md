# Mirar y ver · Rattle · cómo piensa tu código

[![DOI](https://zenodo.org/badge/github/1507678553.svg)](https://doi.org/10.5281/zenodo.25641619)

Libro-guía de Rattle, el lenguaje parecido a Rust que Anthropic publicó el 17 de diciembre de 2026, en el que cada función lleva un contrato demostrado. Forma parte de la colección «Mirar y ver» y sigue la estructura del libro de Lean 4: Jupyter Book 2 (motor MyST), dos rutas y publicación en GitHub Pages.

## Estructura

```
myst.yml                      configuración e índice
index.md                      portada, con el mapa del libro
capitulos/                    un fichero por capítulo
widgets/dosmundos.mjs         el visualizador: lo que corre y lo que se demuestra
widgets/rutas.mjs             el interruptor de las dos rutas
datos/pasos/                  los pasos de cada visualizador
herramientas/pasos.py         escribe los pasos (simula los programas)
herramientas/trazar.py        pasa por AnTT las demostraciones de los capítulos 8 y 10 y guarda lo que contesta
herramientas/comprobar.sh     comprueba las definiciones y los lemas de herramientas/antt y los programas en Rust
herramientas/vista.py         una vista previa del libro en una sola página, sin MyST
herramientas/antt/            las definiciones y lemas del libro
herramientas/rust/            la mayoría de los programas del libro, en Rust corriente
estilo/                       piel AC Institut
.github/workflows/            publicación automática
```

## Trabajar con el libro

```bash
npm ci
npx myst start                          # vista previa
python3 herramientas/pasos.py           # tras cambiar un visualizador
ANTT=/ruta/a/rattle/antt npm run comprobar
```

Qué está comprobado y qué no: `capitulos/17-comprobaciones.md`.

## Antes de publicar

1. Crear el repositorio `rattle-acinstitut` y activar Pages (Settings → Pages → Source: GitHub Actions).
2. Dominio: el flujo supone `rattle.antonychanes.com`. Sin dominio propio, hay que poner `BASE_URL: /rattle-acinstitut` en el paso de construir.

## Cómo citarlo

Chanes Espigares, A. (2026). *Mirar y ver · Rattle · cómo piensa tu código* (versión 0.1.0). AC Institut. <https://doi.org/10.5281/zenodo.25641620>

Ese DOI lleva siempre a la 0.1.0. Para recomendar el libro en general, usa <https://doi.org/10.5281/zenodo.25641619>, que lleva a la última versión.

## Licencia

[CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/deed.es). Además, los programas y las demostraciones escritos para el libro pueden copiarse, modificarse y compartirse libremente para aprender o enseñar. El código citado del repositorio de Rattle es © 2026 Anthropic PBC, con licencia Apache 2.0. © Antonio Chanes Espigares · AC Institut.

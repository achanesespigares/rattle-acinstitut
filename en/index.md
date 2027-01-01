---
title: Mirar y ver · Rattle
subtitle: how your code thinks
---

A guide to learning Rattle by watching, at the same time, the two worlds that every program lives in: what **runs**, with one specific input, and what **is proved**, for every input. *Mirar y ver* is Spanish for “to look and to see”, and it's the name of the collection whose method this book follows. Each idea starts from a familiar situation, is built with code and is checked by visualizing every step.

**Rattle** is a Rust-like language that Anthropic released on December 17, 2026, as a research preview. Every function carries a contract, and the compiler doesn't hand over the executable until there's a proof that the contract is met. This book is the natural companion to the Lean 4 book: there you prove theorems; here you prove programs that you then run.

```{figure} estilo/mapa-libro.svg
:alt: Map of the book. On the left, what runs; on the right, what is proved; in the middle, the contract, which joins them. Below, the binary search project, which uses everything.
:width: 100%

The book at a glance. The numbers are the chapters.
```

## One book, two routes

- The **core route** is the one everybody follows: the idea with a worked example, the program visualized step by step and the exercises.
- The **In depth** sections have a black label. They explain how Rattle works internally. You can skip them without losing the thread.

Your choice is remembered throughout the book, and you can change it whenever you like.

```{anywidget} ./widgets/rutas.mjs
{}
```

## The chapters

Start with [How to read this book](chapters/00-how-to-read.md).

| Part | Chapters |
|---|---|
| I · First steps | [What Rattle is and what it isn't](chapters/01-what-it-is.md) · [Installing it and building a crate](chapters/02-installing.md) · [Starting without proofs](chapters/03-dialect.md) |
| II · Contracts | [Contracts](chapters/04-contracts.md) · [Operators that need a proof](chapters/05-operators.md) · [Writing specifications](chapters/06-specifications.md) · [References: before and after](chapters/07-references.md) |
| III · Proving | [Reading a goal](chapters/08-goals.md) · [Loops: invariant and measure](chapters/09-loops.md) · [Induction](chapters/10-induction.md) · [Type invariants and models](chapters/11-invariants.md) |
| IV · Inside Rattle | [Linear types and panics](chapters/12-linear.md) · [Threads, input and output](chapters/13-threads-io.md) · [What you have to trust](chapters/14-trust.md) |
| Project | [Binary search](chapters/15-project.md) |
| To keep at hand | [Cheat sheet](chapters/16-cheat-sheet.md) · [What has been checked, and how](chapters/17-checks.md) |

:::{warning} A language that's days old
Rattle isn't meant for production: its authors warn that it isn't maintained, hasn't had a security audit and has known bugs. This book is for learning the ideas, which will last longer than the syntax.
:::

:::{note} How to cite this book
Chanes Espigares, A. (2026). *Mirar y ver · Rattle · cómo piensa tu código* (version 0.1.0). AC Institut. [https://doi.org/10.5281/zenodo.25641620](https://zenodo.org/records/25641620)

That reference is for the original Spanish edition; you're reading its English translation. The version cited is stored on Zenodo and doesn't change. To recommend the book, use [https://doi.org/10.5281/zenodo.25641619](https://zenodo.org/records/25641619), which always leads to the latest one.
:::

:::{note} License
Text, diagrams and design: [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/deed.en) © Antonio Chanes Espigares. In addition, the example programs and proofs written for the book may be freely copied, changed and shared for learning or teaching. The code quoted from the Rattle repository is © 2026 Anthropic PBC, under the Apache 2.0 license. This book is independent: Anthropic didn't write or review it.
:::

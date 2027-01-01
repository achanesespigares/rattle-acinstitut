---
title: How to read this book
subtitle: Two worlds on the same page, and what has been checked
---

```{anywidget} ../widgets/rutas.mjs
{}
```

A Rattle program lives in two worlds at once. In one, it **runs**: it receives a 21 and returns a 42. In the other, it **is proved**: you reason about what it will do with any input, without running it. The two worlds share the same text, and almost all the difficulty of learning Rattle lies in knowing which one you're in on each line.

That's why the viewer in this book shows both of them at once.

## The viewer

:::{tip} Predict
If `n` is a `u8` and its value is 21, what do you need to know about `n` to be sure that `n + n` never overflows?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/00-how-to-read-1.json"}
```

- **Step ▶** and **◀** move forward and back, and so do the arrow keys. **Prediction mode** covers the panels until you've thought about it. **Present** goes full screen.
- In the program, the line for the current step is highlighted. Below the program, a sentence says what's happening on that line.
- **What runs** shows the values, with one specific input. The lines of the contract don't run, and the panel says so.
- **What is proved** shows what we know at that point and what's missing. A new fact appears in green. An open goal is amber, turns green when it's proved and is red if it's false.

## How each chapter works

Every chapter follows the same path, as in the rest of the collection: a familiar **starting point**, the **question** that generalizes it, the **idea** behind it, **building it** with code, the **connections** and **what is still missing**, which leads to the next chapter. The exercises come after that, and the answers are at the end.

Anything that isn't essential goes in the **In depth** sections, which have a black label. The switch at the top hides them.

## What you need to know first

You need to know how to program a little, in any language. It helps to have seen Rust, because Rattle looks a lot like it, but each Rust idea is explained when it comes up. The Lean 4 book in this collection helps too, especially for Part III.

## What has been checked and what hasn't

Rattle was released on December 17, 2026, as a research preview. Building it from source takes a machine with 32 GiB of memory and several hours, so this book separates its code into three kinds:

| The code… | How it has been checked |
|---|---|
| copied from the official repository | The file is cited. It's the authors' own code, just as they published it. |
| in AnTT, the language of the proofs | It has gone through the AnTT prover, built from the official repository, except for the blocks that need the Rattle compiler. |
| in Rattle, written for the book | It follows the official guide, and most of the results have been checked with an equivalent version in Rust. It has **not** gone through the Rattle compiler. |

In the viewers, the values come from simulating the program. The goals follow the rules in the official guide and are written to be easy to read: the compiler prints them in a different format, which you'll see in Chapter 8. AnTT checked the definitions and proofs of the original edition, in Spanish; the ones here are the same, with the names changed. The complete list is in [What has been checked, and how](17-checks.md).

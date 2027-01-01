---
title: Reading a goal
subtitle: What's known, what has to be proved and how you answer
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

An exercise that asks for a proof always has the same shape: “knowing that…, prove that…”. The first thing you do on the board is separate the two parts: the data on one side, and on the other what you're asked to prove.

## The question

When the compiler can't prove something on its own, what does it show you? And where do you write the answer?

## The idea

It shows you exactly that: the data and what has to be proved. It calls each thing that has to be proved a **goal** and gives it a name. To answer, you write a definition with that name in `proofs/`.

## Building it

### 1 · An actual goal

This is the goal that the compiler generates for a function in the verified compiler that comes with the repository, abridged by its authors:

```
args : { expr : RefValue expr-Expr-Value; }
eval : { result : ℕ; ensures : { value : ⟦word result ≡ twin.eval self.now⟧ … }; range : eval.result < (2 ^ 64); }
…
goal returns : ⟦result ≡ twin.interpret expr.now⟧
```

*From the official repository: [`examples/exprc`](https://github.com/anthropics/rattle/blob/main/rattle/examples/exprc/README.md).*

- The last line is **what has to be proved**. It's called `returns`: the result meets the `ensures`.
- The others are **what's known**, one for each step of the program up to that point. The call to `eval` contributes its result, its `ensures` and its range.

Here are some names you'll see often:

| Goal | What you have to prove |
|---|---|
| `returns` | that the result meets the `ensures` |
| `overflow_add-sum` | that the sum stored in `sum` fits |
| `in_bounds-a` | that the index used on `a` is in bounds |
| `prove` | what you wrote in a `prove!` |
| `loop-i-preserved` | that the invariant of the loop over `i` is preserved (Chapter 9) |

### 2 · Answering by hand

You can state the goal for `max` separately, in AnTT, and see how the prover answers each attempt:

:::{tip} Predict
The program has an `if`. How many goals will there be when you separate the cases?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/08-goals-1.json"}
```

- `?` is a **hole**: “I don't know what goes here, tell me what's needed”. If you put a name after it, as in `?one`, you can tell several holes apart.
- Above `⊢` is the data, and after it comes what has to be proved. It's the same panel as in Lean.
- `elim` separates the cases, and `grind` closes each one.

In a crate, the answer is written like this:

```antt
pub max {𝓁} : needs.max-needs {𝓁}
max = record { returns = λ known. elim known.if-x-y.branch [ inl way ↦ grind_qf | inr way ↦ grind_qf ] }
```

*From the official repository: [`tests/programs/separate/a/proofs`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/separate/a/proofs/Lib.antt).*

It's less scary if you take it one piece at a time:

- `needs.max-needs` is the list of goals for `max`. Proving the function means filling out that list like a form, with one field per goal.
- `λ known. …` receives what's known. `known.if-x-y.branch` says which branch the `if` took.
- `{𝓁}` is a universe level. You copy it as is.

### 3 · Let the machine try first

You almost never have to write that. With one line in `proofs/Lib.antt`, a tactic tries every goal that you haven't answered:

```antt
pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

With that line, the goal for `max` doesn't need an answer. You only see the goals that are still open.

| Tactic | What it's for |
|---|---|
| `refl` | both sides can be calculated, and they match |
| `omega` | addition, subtraction and comparisons of natural numbers |
| `grind_qf` | equalities, arithmetic and cases, without using general lemmas |
| `grind` | all of that and also the lemmas you give it: `grind (lemma1, lemma2)` |
| `rw` | rewriting with an equality |

### 4 · When the tactic says no

When `omega` says no, it explains why. This is its answer to the false goal from Chapter 5, `low + high < 256`:

```
omega: the goal does not follow from what it read.
All of that holds, and the goal fails, at `low` = 127, `high` = 129.
```

It's a **counterexample**: 127 + 129 = 256. Read it before you touch anything, because there are two possibilities:

- **The values are possible.** There's a bug in the program, or a `requires` is missing.
- **The values are impossible.** The tactic doesn't know a fact that you do know. You have to give it that fact, with a `prove!`, a lemma or a better invariant.

:::{important} The order of the questions
When you're facing an open goal: first, is it true? Then, does it follow from what's written above it? And only then, which tactic?
:::

::::{div}
:class: afondo
### 5 · What not to do

There are shortcuts that close goals without proving anything: weakening the `ensures`, strengthening the `requires` until nobody can call the function, or setting `proved = False`. The compiler accepts all of them, because it doesn't know what you wanted to promise.

These shortcuts are also what you have to watch for if a language model writes the proofs. You don't need to read the proof. You do need to read the changes to the **contract**.

Here's a good habit: once a function is proved, break its body on purpose and check that it stops compiling. If it still goes through, the contract doesn't say what you thought it did.
::::

## Connections

- `?` plays the part of `sorry` in Lean: it leaves the proof half done and shows what's missing. There's one difference: with a hole, there's no executable.
- In Lean, the state changes tactic by tactic. In AnTT, a proof is an **expression**, and the tactics are pieces that you place wherever one is needed.

## What is still missing

The programs we've proved so far went straight from top to bottom. In a loop, the same line runs a thousand times with different values. What do we know on pass 537? [Loops: invariant and measure](09-loops.md).

## Exercises

1. **Data and question.** In `let c = a - b;` with `requires { b ≤ a }`, say what's known and what has to be proved for the subtraction.
2. **Reading a counterexample.** `omega` rejects `a * 2 < 256` with `a` = 128. In your program, `a` is always less than 100. What's missing?
3. **Choosing a tactic.** Which one would you start with? (a) `above 5 [ 3, 8 ] ≡ 1`. (b) `a - b < 256`, when you know that `a < 256`. (c) Something that depends on an `if`.

## Answers

1. We know that `a` and `b` are in the range of their type and that `b ≤ a`. We have to prove that the subtraction doesn't go below zero, which is exactly `b ≤ a`.
2. A fact is missing: nobody has written that `a < 100`. It goes in the `requires` or, if it follows from an earlier calculation, in a `prove!` or in the `ensures` of the function that gives you `a`.
3. (a) `refl`: both sides can be calculated. (b) `omega`: it's arithmetic.
   ```antt
   pub difference-fits : (a b : ℕ) → a < 256 → a - b < 256
   difference-fits a b h = omega
   ```
   (c) `grind_qf`, which separates cases. Or the default tactic, which starts with it.

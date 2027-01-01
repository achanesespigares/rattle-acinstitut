---
title: Writing specifications
subtitle: Saying what you want without saying how it's done
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

You can define the sum of a list in one line: the sum of the empty list is 0, and the sum of a list that starts with *x* is *x* plus the sum of the rest. That definition doesn't say what order to add in or what variable to use. It says **what the sum is**.

## The question

How do you write a definition like that so that a contract can refer to it?

## The idea

In the `specs/` folder you write mathematical functions in **AnTT**. They don't run in the program. It doesn't matter if they're slow: what matters is that you can see at a glance that they say the right thing.

:::{important} You read the specification; the proof is checked
Nobody can check for you that `specs/` says what you meant. That's why it should be simpler than the program. If you find it hard to understand, it isn't a good specification yet.
:::

## Building it

### 1 · A function with no cases

```antt
from Prim.Native.Nat use ℕ, ◌+◌

abbrev pub double : ℕ → ℕ
double n = n + n
```

- An AnTT file **imports nothing by itself**, not even ℕ. Forgetting a `use` is the most common mistake.
- `◌+◌` is the name of the operator `+`: the circles mark where each operand goes.
- `ℕ → ℕ` is the type: from one natural to another.
- `pub` lets you use it from outside, and `abbrev` lets the proofs **see** its definition. Without `abbrev`, `double` would be a closed box.
- Spaces matter: `n+n`, with no spaces, would be the name of a variable.

### 2 · A function on lists

A list can only be one of two things: empty, `[]`, or an element followed by another list, `x ∷ rest`. You write one case for each:

```antt
abbrev pub total : List ℕ → ℕ
total [] = 0
total (x ∷ rest) = x + total rest

abbrev pub above : ℕ → List ℕ → ℕ
above _ [] = 0
above limit (x ∷ rest) = cond (ltb limit x) 1 0 + above limit rest
```

`above limit xs` counts how many elements are greater than `limit`. In the second case, `cond (ltb limit x) 1 0` is 1 if `limit < x` and 0 if not. You give `cond` the condition, the value if it's true and the value if it isn't.

*`above` is from the official reference, section “A loop”.*

### 3 · Testing a definition

Before you use a definition, it's a good idea to test it on a case you know. If both sides can be calculated and they match, the proof is `refl`, “they're the same thing”:

```antt
pub two-above : above 5 [ 3, 8, 5, 9 ] ≡ 2
two-above = refl

pub total-of-three : total [ 10, 20, 12 ] ≡ 42
total-of-three = refl
```

It's a test, with one difference: the prover checks it, and if it fails, the file isn't accepted. Once again, watch the spaces: you write `[ 3, 8 ]`, with a space inside each bracket.

### 4 · Using it in a contract

```rust
#[total]
fn count_above(readings: &[u32], limit: u32) -> usize
    ensures { result ≡ specs.above limit readings.now }
```

*From the official reference, section “A loop”.*

`readings.now` is the list the reference points to. The next chapter explains that `.now`.

### 5 · Defining or characterizing

There are two ways to say the same thing:

- **Define** the result: “it's `largest xs`”, with the function from Exercise 1.
- **Characterize it** by its properties, if the list isn't empty: “it isn't less than any of the elements, and it's one of them”.

The first is usually easier to use in proofs. The second is easier to read, and it leaves the program some freedom. For a function that sorts a list, for example, you ask for the result to be sorted and to have the same elements, without saying what method to use.

::::{div}
:class: afondo
### 6 · Two kinds of naturals, and a subtraction that stops

AnTT has **two** types of natural numbers. The one in `Prim.Native.Nat` is the one programs use: it calculates fast, and it's the one that `omega` and `grind` understand. The one in `std.Nat` is built by adding one at a time and is meant for other things. The same goes for `length`: the one that fits in a contract is the one from `native.List`.

Here's another surprise: AnTT's naturals have no negative numbers, so `3 - 5` is **0**. And `n / 0` is 0 too. In a contract, `a - b` may not mean what it seems to unless you know that *b* ≤ *a*. The same thing happens in Lean.

### 7 · When the program already is the definition

Sometimes the clearest thing is the program itself: an interpreter, for example. A contract can't call a Rattle function, so you write a **twin** in AnTT and prove, with an `ensures`, that the two do the same thing. The repository includes an example that works this way: a [verified compiler](https://github.com/anthropics/rattle/blob/main/rattle/examples/exprc/README.md).
::::

## Connections

- `total` and `above` are **recursive** definitions, like a factorial function in Python or the functions that use `match` in Lean.
- There's one case for `[]` and another for `x ∷ rest`, and that hints at how you'll prove something about them: by induction, in Chapter 10.

## What is still missing

We wrote `readings.now`, not `readings`. Why does a reference need a last name? Because what's on the other side can change: [References: before and after](07-references.md).

## Exercises

1. **Read.** What does this function calculate? What is its value on `[ 3, 8, 5, 9 ]`?
   ```antt
   abbrev pub largest : List ℕ → ℕ
   largest [] = 0
   largest (x ∷ rest) = cond (ltb x (largest rest)) (largest rest) x
   ```
2. **Write.** Define `below`, which takes a limit and a list and returns the **list** of the elements less than the limit. Hint: `xs ++ ys` joins two lists.
3. **Test.** Write a test for `below`.
4. **A debatable definition.** `largest [] = 0`. Do you think that's right? What alternative is there?

::::{div}
:class: afondo
5. **The subtraction.** Is it true in AnTT that `a - b + b ≡ a` for all naturals?
::::

## Answers

1. The largest number in the list. On `[ 3, 8, 5, 9 ]` it's 9.
2. ```antt
   abbrev pub below : ℕ → List ℕ → List ℕ
   below _ [] = []
   below limit (x ∷ rest) = cond (ltb x limit) [ x ] [] ++ below limit rest
   ```
3. ```antt
   pub the-ones-below : below 5 [ 3, 8, 1, 9 ] ≡ [ 3, 1 ]
   the-ones-below = refl
   ```
4. It's a design decision: with naturals, 0 doesn't get in the way much, but you can't tell “empty” from “the largest is 0”. The clearest option is for the function to return an `Option` or for the contract to ask for a list that isn't empty.

::::{div}
:class: afondo
5. No. With *a* = 3 and *b* = 5, `3 - 5 + 5` is 5. You need the hypothesis *b* ≤ *a*.
::::

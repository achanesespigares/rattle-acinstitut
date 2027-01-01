---
title: Cheat sheet
subtitle: Rattle on one page, to keep at hand
---

## The contract

| You write | It means |
|---|---|
| `requires { P }` | the caller proves *P* |
| `ensures name { Q }` | the function promises *Q* |
| `#[total]` | it ends and doesn't panic |
| `#[never_panics]` | it doesn't panic |
| `#[unconfined]` | it can do input and output |
| `prove! { P };` | *P* is proved here and known afterward |
| `ghost name: { P },` | invariant of a type |
| `requires io` · `always io` · `ensures io` | the same, about system calls |

## The values inside a contract

| In the code | In the contract |
|---|---|
| what it returns | `result` |
| `x: &T` | `x.now` |
| `x: &mut T` | `x.old`, `x.new` |
| `u8`, `u32`, `usize` | ℕ |
| `i32`, `i64` | ℤ, with `<ℤ`, `+ℤ`, `pos 5` |
| `Vec<T>`, `[T; N]` | the list of its elements |
| `f(a, b)` | `f a b` |
| `xs.len()` | `length xs.now` |
| a constant `K` | `types.K` |

## The symbols

| Symbol | Read it as | Symbol | Read it as |
|---|---|---|---|
| `≡` | is equal to | `×` | and |
| `≢` | is different from | `⊎` | or |
| `→` | implies; function | `¬` | not |
| `≤` `<` | is less than or equal to, is less than | `λ x. e` | the function that takes *x* to *e* |
| `[]` | empty list | `x ∷ xs` | *x* followed by *xs* |
| `++` | join lists | `⊢` | what has to be proved |

In AnTT, spaces separate names: you write `n + 1` and `[ 1, 2 ]`, never `n+1` or `[1, 2]`.

## The operations that need a proof

| Operation | You prove |
|---|---|
| `+` `-` `*` | that the result fits |
| `/` `%` | that the divisor isn't zero and that the quotient fits |
| `a[i]` | that `i` is in bounds |
| `as` | that the number fits in the new type |
| `<<` `>>` | that the shift isn't negative and is less than the number of bits |
| `f32`, `f64` | that the result isn't NaN |

## The tactics

| Tactic | What it's for |
|---|---|
| `refl` | what you can calculate |
| `omega` | arithmetic on naturals |
| `grind_qf` | cases, equalities and arithmetic |
| `grind (lemma)` | all of that, with the lemmas you give it |
| `rw equality` | rewriting |
| `elim h [ … ]` | separating cases |
| `?name` | leaving a hole and seeing what's missing |

## A loop, in three questions

1. What's true on every pass? What's done plus what's left gives the total.
2. What number goes down on every pass?
3. What bounds, lengths or invariants do you have to remember?

## An open goal, in three questions

1. Is it true?
2. Does it follow from what's written above it?
3. With which tactic or which lemma?

## The commands

| Command | What it does |
|---|---|
| `bazel run //PACKAGE:NAME.dev` | checks what has changed |
| `… -- --only PREFIX` | only those functions |
| `bazel build //PACKAGE` | checks everything: the verdict |
| `antt check src` | checks an AnTT project |
| `antt check --allow-holes FILE` | checks a file and shows the holes |

## From Rust to Rattle

| In Rust | In Rattle |
|---|---|
| a `struct` is destroyed automatically | you need `#[derive(Drop)]` |
| `+` is checked or wraps around | you prove it, or you use `wrapping_add` |
| a panic unwinds the stack | a panic aborts |
| `unsafe`: “trust me” | `unsafe`: “prove it by hand” |
| Cargo | Bazel |

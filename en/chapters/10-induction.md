---
title: Induction
subtitle: The lemma the machine doesn't find on its own
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

If you add 3 + 8 + 5 + 9 all at once, you get 25. If you add 3 + 8, then 5 + 9, and then add the two results together, you also get 25. The same thing happens with any list, wherever you cut it. Everybody knows that, but “everybody knows that” isn't a proof.

## The question

How do you prove something for **all** lists, if there are infinitely many and they can be as long as you like?

## The idea

Every list is either `[]` or `x ∷ xs`, where `xs` is shorter. If you prove something for `[]`, and you prove it for `x ∷ xs` **assuming that it already holds** for `xs`, then it's proved for all lists. That's induction.

:::{important} In AnTT, induction is recursion
You write a proof by induction as a recursive function: one case for `[]`, another for `x ∷ xs`, and in the second one it calls itself with `xs`. That call **is** the induction hypothesis.
:::

## Building it

### 1 · Adding up two lists joined together

:::{tip} Predict
What will `omega` answer if you ask it directly, without separating cases?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/10-induction-1.json"}
```

This is the complete proof:

```antt
pub total-append : (xs ys : List ℕ) → total (xs ++ ys) ≡ total xs + total ys
total-append [] ys = omega
total-append (x ∷ xs) ys = omega (total-append xs ys)
```

The tactics **don't do induction**. You separate the cases and give the hypothesis, in parentheses. The tactic does the calculation.

### 2 · The same mold, another lemma

Counting the ones above a limit splits up the same way:

```antt
pub above-append : (limit : ℕ) (xs ys : List ℕ)
    → above limit (xs ++ ys) ≡ above limit xs + above limit ys
above-append limit [] ys = omega
above-append limit (x ∷ xs) ys = omega (above-append limit xs ys)
```

So does filtering, with one difference: the result is a list, not a number. `omega` knows nothing about lists. You have to use `grind` and give it one more law, the associative law of `++`:

```antt
pub below-append : (limit : ℕ) (xs ys : List ℕ)
    → below limit (xs ++ ys) ≡ below limit xs ++ below limit ys
below-append _ [] _ = refl
below-append limit (x ∷ xs) ys = grind (append_assoc, below-append limit xs ys)
```

*`below-append` is from the guide for agents in the official repository, [`skills/rattle`](https://github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md).*

### 3 · An inequality

Not everything is an equality. Counting never gives more than the length:

```antt
pub above-length : (limit : ℕ) (xs : List ℕ) → above limit xs ≤ length xs
above-length limit [] = omega
above-length limit (x ∷ xs) = grind (above-length limit xs)
```

### 4 · Using the lemma in a program

Once you've proved a lemma in `proofs/Lib.antt`, you add it to the default tactic, and from then on the tactic uses it:

```antt
pub ruleset default_tactic = (auto, append-nil, append_assoc, below-append)
```

The lemma has to be `pub` and has to come before that line.

### 5 · How to look for a lemma

When a goal is true and won't close, what's missing is almost always a lemma about your definitions. Three questions help you find it:

1. Which function from `specs/` appears in the goal?
2. Which list does its recursion go through?
3. What does the program do with that list: add to the end, split it, change an element?

The lemma says how that function gets along with that operation: “`total` of a list that you add to…”, “`above` of a list that you split…”.

::::{div}
:class: afondo
### 6 · Why a proof can't call itself with the same arguments

`total-append xs ys = total-append xs ys` would be a “proof” of anything at all. AnTT rejects it: the call has to be on a **part** of the argument, such as `xs` inside `x ∷ xs`. That makes sure that the recursion reaches `[]`.

It's the same condition as the measure of a loop, and for the same reason: an argument that goes around in circles doesn't prove anything.

### 7 · Loop and recursion, the same idea

The invariant in Chapter 9 and the induction in this one look alike because they're the same thing seen from two sides. The loop goes through the list from left to right and accumulates a result. The recursive definition takes it apart from the front. The invariant is the bridge: “what you've accumulated, plus the definition applied to the rest”.
::::

## Connections

- In the Lean book, `induction` opens two goals and gives the hypothesis a name. Here you write the two cases by hand, and the hypothesis is the recursive call.
- Induction on numbers uses the same mold, with `zero` and `suc n` instead of `[]` and `x ∷ xs`.

## What is still missing

So far the conditions have gone on the functions: each one asks for what it needs. But some properties belong to the **data**: a valid date, a sorted list, an even number. Do you have to repeat them in every contract? [Type invariants and models](11-invariants.md).

## Exercises

1. **With a pencil.** Prove on paper, without AnTT, that `length (xs ++ ys) = length xs + length ys`. Point out where you use the hypothesis.
2. **Fill it in.** Complete the second case:
   ```antt
   pub below-length : (limit : ℕ) (xs : List ℕ) → length (below limit xs) ≤ length xs
   below-length limit [] = omega
   below-length limit (x ∷ xs) = grind (lengths, ?)
   ```
3. **Do you need induction?** Decide whether these statements need it: (a) `total (0 ∷ xs) ≡ total xs`; (b) `total (xs ++ [ 0 ]) ≡ total xs`.

## Answers

1. If `xs` is empty, both sides are `length ys`. If it's `x ∷ xs`, the left side is 1 + `length (xs ++ ys)`, which **by hypothesis** is 1 + `length xs` + `length ys`. The right side is (1 + `length xs`) + `length ys`. They're equal.
2. `below-length limit xs`, the call with the shorter list. (`lengths` is a bundle of laws about lengths.)
3. (a) No: you can calculate `total (0 ∷ xs)`, and it gives `0 + total xs`. (b) Yes, because the 0 is at the end and the definition starts from the front. Or you use `total-append`, which already has the induction inside it.

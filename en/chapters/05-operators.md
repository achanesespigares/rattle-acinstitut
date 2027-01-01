---
title: Operators that need a proof
subtitle: Adding, dividing, indexing and converting, with no safety net and no falls
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

On the board, before you divide by *x*, you write “if *x* ≠ 0”. Before you take the square root of *y*, you write “if *y* ≥ 0”. These are conditions that you check once, in your head, and never look at again.

In programming languages, that condition is checked **every time** the operation runs, or it isn't checked at all.

## The question

Which operations have a hidden condition? And can you prove that condition just once, the way you do on the board?

## The idea

In Rattle, every operation with a condition creates a **goal**. There's no check at runtime: there's a proof at compile time.

| You write | You prove |
|---|---|
| `a + b`, `a - b`, `a * b`, `-a` | that the result fits in its type |
| `a / b`, `a % b` | that `b` isn't zero and that the quotient fits |
| `a << n`, `a >> n` | that `n` isn't negative and is less than the number of bits |
| `a[i]` | that `i` is in bounds |
| `&a[i..j]` | that the range is in bounds |
| `n as u8` | that the number fits |
| operations with `f32` and `f64` | that the result isn't NaN |

## Building it

### 1 · The bug you don't see

This is the function from Chapter 1, now in Rattle:

:::{tip} Predict
Which goal will be left open? For which values is it false?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/05-operators-1.json"}
```

The goal is **false**, and that's good news: the problem isn't that you lack the skill to prove it, it's that the program has a bug. This same bug sat for [about nine years](https://research.google/blog/extra-extra-read-all-about-it-nearly-all-binary-searches-and-mergesorts-are-broken/) in the Java library's binary search. It only showed up with lists of about a billion elements.

### 2 · The same calculation, in a different order

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/05-operators-2.json"}
```

- The **subtraction** `high - low` needs `low ≤ high`. That follows from the `requires`.
- The **division** by 2 doesn't need anything: the divisor is a nonzero number written in the code.
- The **addition** `low + half` needs the sum to fit. Since it doesn't go past `high`, which is already a `u8`, it fits.

You can check the mathematical part of that addition, and of the promise `below_end`, separately in AnTT:

```antt
pub midpoint : (low high : ℕ) → low < high → low + (high - low) / 2 < high
midpoint low high h = omega
```

`omega` solves addition, subtraction and comparisons of natural numbers, and also division by a fixed number.

### 3 · Three ways to close a goal

When an operation can't be proved, there are three ways out. Take `a + b` for any two `u8`s:

**Ask for it.** Let the caller prove it.

```rust
#[total]
pub fn add(a: u8, b: u8) -> u8
    requires { a + b < 256 }
    ensures { result ≡ a + b }
{
    a + b
}
```

**Check it.** Use an `if`: inside that branch, you know that the sum fits.

```rust
if b <= 255 - a { a + b } else { 255 }
```

**Change the operation.** If you really do want it to wrap around, say so.

```rust
a.wrapping_add(b)
```

:::{important} The question the compiler asks
Every open goal is a question: why does it fit? Why is it in bounds? If you have the answer, write it down. If you don't, you may have found a bug.
:::

### 4 · `prove!`, a fact along the way

Sometimes the reason is clear, but you have to say it. `prove!` adds a goal at that point and, from then on, a fact:

```rust
let (left, right) = (a / 2, b / 2);
prove! { left + right < 256 };
left + right
```

*From the official guide, section “Proofs”.*

`prove!` doesn't run, and it isn't part of the contract. It's the “note that…” of a proof on the board. In AnTT, that fact is:

```antt
pub halves : (a b : ℕ) → a < 256 → b < 256 → a / 2 + b / 2 < 256
halves a b pa pb = omega
```

::::{div}
:class: afondo
### 5 · Floating-point numbers

With `f64`, the condition is that the result isn't **NaN**, the value you get from 0/0 or ∞ − ∞. It's a more awkward goal, because an `f64` that comes in as an argument could already be a NaN, and the automatic tactic knows nothing about floating-point numbers.

If you want to accept NaNs, there's a type for that: `MaybeNan<f64>`. And it's worth knowing that only the operators and `f64::sqrt` carry that condition. Methods such as `mul_add` or `hypot` can give a NaN even in a verified program.

The repository has an example that would be at home in any classroom, [`tests/programs/quadratic`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/quadratic/roots/src/lib.rt), which calculates a root of *ax*² + *bx* + *c*. To keep everything under control, it requires the coefficients to be moderate and *a* not to be zero, and it promises the value of the formula **with rounding at every step**. It doesn't promise the exact root: for *a* = 1, *b* = 10⁹ and *c* = 1, the result is 0.
::::

## Connections

- Binary search uses this midpoint, and it's the project in Chapter 15.
- In the Python book, integers don't overflow: they grow. In R and Julia, they do have a fixed size. In Rattle you choose the size and prove that it's enough.

## What is still missing

In the contracts we've used `≤`, `+` and not much else. To promise that a function counts, sorts or searches, you need a richer vocabulary. You write it yourself: [Writing specifications](06-specifications.md).

## Exercises

1. **The condition.** What do you have to prove in `total / n`? What about in `items[i + 1]`? (Careful: there you have to prove two things.)
2. **How much to ask for.** Write the weakest `requires` that lets you calculate `a * 10` with `a: u8`.
3. **With an `if`.** Write, without `requires`, a function `capped_sum(a: u8, b: u8) -> u8` that returns `a + b` if it fits and 255 if it doesn't.
4. **The conversion.** `let n: u32 = 300; n as u8`. What does Rust do? What about Rattle?

## Answers

1. In `total / n`, you have to prove that `n` isn't zero (and, with signed numbers, that the quotient fits). In `items[i + 1]`, you have to prove that `i + 1` fits in a `usize` **and** that `i + 1` is less than the length.
2. `requires { a < 26 }`: 25 · 10 = 250 fits, and 26 · 10 = 260 doesn't.
3. ```rattle
   #[total]
   pub fn capped_sum(a: u8, b: u8) -> u8 {
       if b <= 255 - a { a + b } else { 255 }
   }
   ```
   `255 - a` doesn't go below zero because `a` is a `u8`. Writing `if a + b <= 255` wouldn't work: the addition already needs its proof inside the condition itself.
4. Rust truncates it to 44, with no warning. Rattle asks you to prove that 300 < 256, which is false, so the program doesn't compile.

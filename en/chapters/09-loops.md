---
title: "Loops: invariant and measure"
subtitle: What's true on every pass
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

You're counting a wad of bills one by one. At any moment you can say something that's true: “the ones I've counted plus the ones left in my hand are all the bills in the wad”. It's true at the start, it's still true after each bill and, when your hand is empty, it says exactly what you wanted to know.

## The question

A loop can make a thousand passes or none. How do you prove something about it without going through them?

## The idea

With a sentence like the one about the wad. It's called an **invariant**, and you prove it in three steps:

1. **It holds on entry.**
2. **It's preserved**: if it holds at the start of a pass, it holds at the end.
3. **On exit, it gives you what you wanted.**

And to know that the loop ends, you need a number that goes down on every pass: the **measure**.

## Building it

### 1 · Counting the ones above a limit

```rust
#[total]
fn count_above(readings: &[u32], limit: u32) -> usize
    ensures { result ≡ specs.above limit readings.now }
{
    let mut count = 0;
    for &x in readings {
        if x > limit {
            count += 1;
        }
    }
    count
}
```

*From the official reference, section “A loop”.*

:::{tip} Predict
With `[3, 8, 5, 9]` and a limit of 5, what do you get, after each pass, if you add how many have been counted so far and how many are left to count?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/09-loops-1.json"}
```

Look at the **check**: the sum is 2 on every pass. The numbers being added change, but the total doesn't.

### 2 · Where you write it

The invariant doesn't go in the program, but in `proofs/Invariants.antt`:

```antt
abbrev pub count_above {𝓁} : count_above-given {𝓁, _}
count_above = record {
  loop-x = λ now. (now.count + above now.limit now.x-iterator ≡ above now.limit now.readings.now) × (now.count + length now.x-iterator ≤ length now.readings.now);
}
```

- `loop-x` is the loop over the variable `x`.
- `now` gives the value of each variable **at that moment**: `now.count`, `now.limit`.
- `now.x-iterator` is the list of what **remains** for the loop to go through.
- `×` joins the two parts. The first one gives the promise. The second one, that `count` never goes past the length, is needed so that `count += 1` doesn't overflow.

### 3 · The three steps, proved

You can state this loop's goals in AnTT and check them one by one. Here's the invariant, written as a definition:

```antt
abbrev pub Invariant : (limit : ℕ) (readings : List ℕ) (count : ℕ) (remaining : List ℕ) → Type 0
Invariant limit readings count remaining =
    (count + above limit remaining ≡ above limit readings)
    × (count + length remaining ≤ length readings)
```

**On entry**, with `count = 0` and the whole list ahead:

```antt
pub on-entry : (limit : ℕ) (readings : List ℕ) → Invariant limit readings 0 readings
on-entry limit readings = (grind, omega)
```

**It's preserved** when `x` is above the limit (the other branch is a separate goal, and you prove it the same way):

```antt
pub preserved-yes : (limit : ℕ) (readings : List ℕ) (count x : ℕ) (rest : List ℕ)
    → Invariant limit readings count (x ∷ rest)
    → limit < x
    → Invariant limit readings (count + 1) rest
preserved-yes limit readings count x rest inv greater = (grind, omega)
```

**On exit**, when nothing remains:

```antt
pub on-exit : (limit : ℕ) (readings : List ℕ) (count : ℕ)
    → Invariant limit readings count []
    → count ≡ above limit readings
on-exit limit readings count inv = grind
```

None of the three mentions a specific list. That's why they work for a thousand passes and for none.

### 4 · Finding the invariant

Here's a recipe that works with loops that go through a list:

:::{important} What's done plus what's left is the total
Write the final result as a function of the whole list. The invariant is: **what you've accumulated, together with that function applied to what remains, gives the final result**.
:::

| Program | Invariant |
|---|---|
| adding up | `sum + total remaining ≡ total items` |
| counting | `count + above limit remaining ≡ above limit items` |
| filtering | `kept ++ below limit remaining ≡ below limit items` |

### 5 · Proving that it ends

A `for` over a list ends because the list runs out: you don't have to say anything. A `while` needs a measure, a natural number that goes down on every pass:

```antt
loop-i-measure = λ now. length now.items - now.i;
```

If `i` grows and never goes past the length, the difference goes down. And a natural number can't go down forever.

::::{div}
:class: afondo
### 6 · What the loop forgets

Inside the loop and after it, all we know about the past is **what the invariant says**. If `len` was 10 before the loop and the loop changes `len`, the prover no longer knows anything about `len` except what you've written.

That's why the invariants that fail are usually true but **too short**. These are the things people most often forget:

- the bounds on the indices, such as `now.low ≤ now.high`;
- that a length hasn't changed;
- the invariant of a `struct` that the loop modifies.

If you can't get the goal `loop-i-preserved` to close, don't try another tactic yet. Ask yourself what you know about the start of the pass that isn't written down.
::::

## Connections

- The three steps are a **proof by induction** in disguise: entering the loop is the base case, and being preserved is the inductive step.
- In physics, an invariant is a **conservation law**: energy changes form, but the total doesn't change.
- In the Python book's viewer, you understand a loop by watching how the variables change. Here you understand it by looking at what **doesn't** change.

## What is still missing

`kept ++ below limit remaining` showed up in the table. To prove that this invariant is preserved, you need a law about `++`: when you join three lists, it doesn't matter how you group them. That one comes with the library. But nobody knows the laws of **your** definitions yet, the ones in `specs/`. The tactics don't make them up: you have to prove them. [Induction](10-induction.md).

## Exercises

1. **Complete the invariant.** A loop finds the largest number in a list and keeps it in `best`, which starts at 0. Write the invariant with `largest` (Chapter 6) and `max`.
2. **Does it hold or not?** For the counting loop, is `count ≤ length readings` an invariant? Is it enough to prove the promise?
3. **The measure.** On each pass, a loop `while low < high` does either `low = low + 1` or `high = high - 1`. Give a measure.
4. **The one that doesn't end.** Why is there no measure for `while n != 1 { if n % 2 == 0 { n = n / 2 } else { n = 3 * n + 1 } }`?

## Answers

1. `max best (largest remaining) ≡ largest items`. On entry, the maximum of 0 and `largest items` is `largest items`. On exit, `largest [] = 0`, which leaves `best`.
2. It's true on every pass, because you never count more than there are. But on its own it doesn't work as an invariant: it isn't preserved. If `count` were already equal to the length, adding one more would break it. You also have to say how many remain, as the second part of our invariant does. And it isn't enough for the promise either: a program that always returns 0 meets it too.
3. `high - low`. It goes down by 1 in both cases.
4. If `n` starts at zero, the loop never ends, because half of zero is zero. And for the other numbers, nobody knows whether it always ends: that's the Collatz conjecture. A measure, a number that went down on every pass, would prove it. You can write the loop in the Rust dialect, but not in a `#[total]` function.

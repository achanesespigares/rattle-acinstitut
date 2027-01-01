---
title: Type invariants and models
subtitle: Properties that travel with the data
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

If somebody gives you a fraction “in lowest terms”, you don't check the greatest common divisor: the words already say it. Whoever built it took care of that.

## The question

Can you put a label like that on a data type, so that whoever receives a value can rely on the label and whoever builds one can't skip it?

## The idea

You add two things to a `struct`, and they only exist in the proofs:

- an **invariant**: a property that every value of the type has;
- a **model**: the mathematical object that stands for the value in contracts.

You write both of them with the word `ghost`. They take up no memory and no time.

## Building it

### 1 · A number that's always even

```rust
use std::marker::Model;

#[derive(Drop)]
pub struct Even {
    n: u8,
    ghost even: { n % 2 ≡ 0 },
}

impl Model for Even {
    ghost Value = { ℕ };
    ghost Even = { λ n. n };
}

impl Even {
    #[total]
    pub fn new() -> Even
        ensures { result ≡ 0 }
    {
        Even { n: 0 }
    }
}
```

*From the official guide, section “Invariants and models”.*

- `ghost even` is the invariant. It looks like a field, but it only exists for the prover.
- `ghost Value = { ℕ }` says that a contract sees an `Even` as a natural number.
- `ghost Even = { λ n. n }` says which number: the one in the field `n`. In general, `λ` receives the fields and calculates the model.
- Thanks to the model, `new` promises `result ≡ 0`. Without it, we'd have to talk about an `Even` with its fields.

### 2 · Changing it without breaking it

We add a method that moves on to the next even number:

:::{tip} Predict
Which goal appears on the way out of `next` that wouldn't appear if `n` were a `u8` on its own?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/11-invariants-1.json"}
```

You **receive** the invariant on the way in and **hand it over** on the way out. Along the way, you can break it for a moment while you change the fields. This is the calculation that closes the goal:

```antt
pub still-even : (n : ℕ) → n % 2 ≡ 0 → (n + 2) % 2 ≡ 0
still-even n even = omega
```

### 3 · Hiding what's inside

The model lets you change the implementation without touching the code that uses it. In the repository there's a **search tree** that looks like a set from the outside:

```rust
pub struct Tree {
    key: u8,
    left: Option<Box<Tree>>,
    right: Option<Box<Tree>>,
    ghost smaller: { (k : ℕ) → (specs.keys left).has k ≡ true → k < key },
    ghost larger: { (k : ℕ) → (specs.keys right).has k ≡ true → key < k },
}
```

```rust
pub fn contains(&self, key: u8) -> bool
    ensures { result ≡ self.now.has key }
```

*From the official repository: [`tests/programs/set/tree`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/set/tree/src/lib.rt).*

`contains` looks at **only one side** of the tree. It's correct only because the invariant guarantees that the smaller keys are on the left and the larger ones on the right. And its contract mentions neither trees nor sides: it says whether the key is in the set.

:::{important} Three texts, three readers
The **model** is for whoever uses the type. The **invariant** is for whoever writes its methods. The **code** is for the machine.
:::

::::{div}
:class: afondo
### 4 · When the invariant is required

It's required as late as possible: when the value is used as a whole or when the borrow is given back, and not after each assignment. That's why a loop that changes a field only preserves what **its own** invariant says, and not what the type's invariant says.

There's another detail that confuses people. In a type with a model, the proofs of a method don't know the invariant until the code touches a field (to keep things simple, the viewer above shows it from the start). If a goal won't close and it seems obvious from the invariant, a line like `let _n = self.n;` may be enough.

And from the outside, the invariant **can't be seen**. If you want whoever uses `Even` to know that the number is even, promise it to them in the `ensures` of a method.
::::

## Connections

- This is the **encapsulation** of object-oriented programming, with one difference: here the class doesn't just hide its data. It also proves that it keeps the data in order.
- An `Even` is like the subtype `{n : ℕ // Even n}` in the Lean book: a number together with the proof that it's even.

## What is still missing

There's a `#[derive(Drop)]` above `Even`, and we haven't said what it's for. What happens if you remove it? A program that creates an `Even` and lets it get lost doesn't compile, for a reason that doesn't exist in Rust: [Linear types and panics](12-linear.md).

## Exercises

1. **Write the invariant** of a `Percent { value: u8 }` that never goes past 100.
2. **Is it preserved?** A method adds two `Even`s. What do you have to prove, besides the invariant?
3. **Choosing a model.** What model would you give to a stack made with a vector and a counter? What about a date with a day, a month and a year?
4. **One invariant too many.** What happens if you write `ghost strange: { n < 0 }` for a `u8`?

## Answers

1. `ghost at_most: { value ≤ 100 },`.
2. You have to prove that the sum fits in a `u8`. The invariant takes care of itself:
   ```antt
   pub sum-of-evens : (a b : ℕ) → a % 2 ≡ 0 → b % 2 ≡ 0 → (a + b) % 2 ≡ 0
   sum-of-evens a b pa pb = omega
   ```
3. For the stack, the list of its elements: `ghost Value = { List T }`. For the date, it depends on what you need it for: the number of days since a fixed date is handy for comparing and subtracting.
4. No value meets that invariant. You can declare the type, but nobody will be able to build one.

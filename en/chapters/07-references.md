---
title: "References: before and after"
subtitle: Lending a value and saying what has happened to it
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

You lend a book to a classmate. There are two ways to do it: they read it and give it back just as it was, or they underline parts of it and give it back underlined. Either way, it's still yours.

In Rattle, as in Rust, each value has a single **owner**, who can lend it in those two ways.

## The question

If a function borrows a value and changes it, how does its contract say what has changed, when the name is the same before and after?

## The idea

With last names.

| Borrow | It allows | In the contract |
|---|---|---|
| `&T` | reading; there can be many at once | `x.now`, the value it points to |
| `&mut T` | writing; there can be only one | `x.old`, the value at the time of the call, and `x.new`, the value when the borrow ends |

## Building it

### 1 · Adding one

:::{tip} Predict
After calling `add_one(&mut a)`, what does the caller know about `a`, if it can't see the body of the function?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/07-references-1.json"}
```

- `&mut a` lends `a` for writing. While the borrow lasts, nobody else can use `a`.
- `*n += 1` changes what's **on the other side** of `n`.
- `n.new ≡ n.old + 1` tells the whole story: what was there and what's there now.
- The caller works only with the contract. You can change the body of `add_one` without touching the proof of `eight`, as long as the contract stays the same.

### 2 · Adding to a vector

This is the contract of `push`, in the official guide:

```rust
pub fn push(&mut self, value: T)
    ensures { self.new ≡ self.old ++ [ value ] }
```

“The new vector is the old one with `value` at the end.” It's one line, and it says nothing about memory, capacity or copies. All of that exists in the body and is proved, but you don't need it to use `push`.

### 3 · What you don't say is lost

:::{warning} Half a promise
With `ensures { length self.new ≡ length self.old + 1 }`, whoever calls `push` will know that there's one more element. They won't know which one, or that the others are still there. And they won't be able to prove it, even though it's true.
:::

The contract is **all** that the caller sees. If a proof gets stuck right after a call, the first thing to check is whether that function's `ensures` says enough.

### 4 · Lending a part

A function can return a borrow of part of a value. This method lends you the element at `index` in a vector so that you can change it:

```rust
pub fn at_mut(&mut self, index: usize) -> &mut T
    requires { index < length self.old }
    ensures is_element { specs.IsAt self.old index result.old }
    ensures writes_back { self.new ≡ specs.set self.old index result.new }
```

*From the official repository: [`tests/programs/vec/vec`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/vec/vec/src/lib.rt).*

The second promise is about the **future**: the final vector will be the old one with `result.new` at position `index`, whatever value you leave there. When the function is written, that value doesn't exist yet.

::::{div}
:class: afondo
### 5 · A value that doesn't exist yet

How do you prove something about `result.new` before the caller has written it? The technique is called **prophecy**: you give the final value a name, you reason with that name and, when the borrow ends, you find out what it was. RustHorn brought it to Rust, RustHornBelt (2022) proved that it also works when there's `unsafe` code underneath, and Rattle's logic builds on that work.

The **borrow checker** makes sure that there's only one writer. Thanks to that, if you hold `&mut a`, nobody else is changing `a`, and “the value before” and “the value after” make sense. In a language where several pointers can write to the same place, this contract wouldn't be enough.
::::

## Connections

- In Python, a function that receives a list and modifies it doesn't say so anywhere: you have to read the body or trust the documentation. `.old` and `.new` are that documentation, with a proof.
- In physics this is how you describe a process: an initial state, a final state and the law that connects them.

## What is still missing

We've seen goals close on their own, with a label that said `omega` or `grind_qf`. What happens when they don't close? What does an actual goal look like, and how do you answer it? [Reading a goal](08-goals.md).

## Exercises

1. **Which borrow?** Say whether each of these needs `&T`, `&mut T` or the value itself: printing a list, emptying it, adding it up.
2. **The contract for swapping.** Write the `ensures` of `fn swap(a: &mut u8, b: &mut u8)`.
3. **Emptying.** Write the `ensures` of `fn clear(&mut self)` for a vector.
4. **A dangerous promise.** `fn sort(items: &mut [u32]) ensures { specs.IsSorted items.new }`. Write a body that meets it and doesn't sort anything.

## Answers

1. Printing and adding up need `&T`. Emptying needs `&mut T`.
2. ```rattle
   ensures { (a.new ≡ b.old) × (b.new ≡ a.old) }
   ```
3. `ensures { self.new ≡ [] }`.
4. Set every element to zero: `for x in items { *x = 0; }`. The list ends up sorted. What's missing is a promise that `items.new` has the same elements as `items.old`, perhaps in a different order.

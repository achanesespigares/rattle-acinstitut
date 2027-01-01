---
title: Linear types and panics
subtitle: Values you can't forget
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

Think of an uncashed check, a file left open, a reservation that nobody has confirmed. With some things, it isn't enough to stop using them: you have to do something with them.

## The question

Can a language keep you from **forgetting** a value?

## The idea

In Rattle, a type is **linear** unless you say otherwise: each value has to be consumed exactly once. Not twice, and not zero times.

| Type | Using it twice | Letting it get lost |
|---|---|---|
| linear (the default in Rattle) | no | **no** |
| with `Drop` (the usual case in Rust) | no | yes: it's destroyed automatically |
| with `Copy` (numbers, for example) | yes | yes |

## Building it

### 1 · A ticket you have to use

```rust
struct Ticket(u8);

fn main() -> u8 {
    let ticket = Ticket(7);
    let Ticket(number) = ticket;
    number
}
```

- `Ticket(7)` creates the value. From then on, there's a debt.
- `let Ticket(number) = ticket;` **takes it apart**: it names all its fields and consumes it.
- Without that line, the compiler rejects the program, because `ticket` would be lost at the end of `main`.

The program returns 7.

### 2 · Saying that a value can be thrown away

If you want Rust's behavior, you ask for it:

```rust
#[derive(Drop)]
struct Pause {
    is_over: bool,
}
```

*From the official guide, section “Types are linear unless they implement `Drop`”.*

This affects generic code too. A function that throws away a value of type `T` has to ask for `T: Drop`, because `T` could be linear.

:::{tip} The most common mistake when you come from Rust
You write a `struct`, use it as usual and get a complaint that it's being lost. The solution is almost always `#[derive(Drop)]`. If it really mustn't get lost, the complaint is the feature you were looking for.
:::

### 3 · A panic aborts

In Rust, a panic unwinds the stack: it goes back up through the calls and destroys their values along the way. Not in Rattle: the process **dies on the spot**, with the signal `SIGILL`, and no destructor runs.

That makes the proofs simpler, because there are no hidden paths. And it has a practical consequence: don't count on a destructor to save your data if something goes wrong.

::::{div}
:class: afondo
### 4 · A `match` consumes too

A linear `enum` is only consumed if **every** branch picks up its linear fields. That includes a branch that panics: you write `Some(_rest) => unreachable!()`, with a name for what it picks up.

A `for` loop destroys its iterator when it ends, so to take linear elements out of a collection you use `while let`.

And linear doesn't mean “leak-free”. A value can stay forever in a static variable or in a cycle of `Rc`. It isn't forgotten by accident, but there's no guarantee that it gets where it was going either.

### 5 · Other differences from Rust

- **Generic code is proved once**, for all the types that meet its conditions, and it can be compiled just once, as in Swift. In Rust, a copy is generated for each type.
- **`str`, `[T]` and `dyn Trait` aren't types** in their own right. `&str`, `&[T]` and `Box<dyn Trait>` are.
- **There are no** procedural macros, there's no `union` or `static mut`, and there's no package manager.
- **`lock()` and `join()`** give their result directly, without `unwrap()`.
::::

## Connections

- Rust is **affine**: each value is used at most once. Rattle is **linear**: exactly once. The only difference is the “zero times”.
- In logic there's **linear logic**, where a hypothesis is used up when you use it. “I have a euro” and “with a euro I can buy a coffee” give “I have a coffee”, but no longer “I have a euro”.

## What is still missing

There's a single owner, a single writer, and nothing gets lost. What's left of that order when there are **two threads** at once, or when the program talks to the outside world? [Threads, input and output](13-threads-io.md).

## Exercises

1. **Does it compile?** With `struct Ticket(u8);`, say whether the compiler accepts each body: (a) `let t = Ticket(1); 0`; (b) `let t = Ticket(1); let Ticket(n) = t; n`; (c) `let t = Ticket(1); let Ticket(a) = t; let Ticket(b) = t; a`.
2. **Choosing.** Linear, `Drop` or `Copy`? A point (*x*, *y*), an open database transaction, a string.
3. **A dangerous `Drop`.** What do you lose if you put `#[derive(Drop)]` on the transaction?

## Answers

1. (a) No: `t` is lost. (b) Yes. (c) No: `t` is consumed twice.
2. The point is `Copy`. The transaction is linear: you have to commit it or roll it back. The string is `Drop`: copying it costs something, but throwing it away does no harm.
3. You lose the guarantee that somebody decides. You could open a transaction and forget about it, and the compiler wouldn't say anything.

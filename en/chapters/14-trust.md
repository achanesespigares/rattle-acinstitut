---
title: What you have to trust
subtitle: What a proof doesn't cover
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

A theorem in geometry holds on the ideal plane. On a crumpled sheet of paper, the angles of a triangle don't add up to 180°. The proof is correct. What fails is that the paper isn't the plane.

## The question

When Rattle says that an executable is verified, what is it assuming about the world?

## The idea

Every verification has three layers to look at: **the statement** (does it say what I want?), **the tools** (do they check properly?) and **the model** (does it behave like the actual machine?). Rattle's proofs don't cover any of the three. They reduce everything else to them.

## Building it

### 1 · What it guarantees

According to the official documentation, if the trusted base is correct, every run of a verified program:

- has no undefined behavior, for any input and any order of the threads;
- meets the contract of `main`;
- ends, if `main` is total, no thread is starved and Linux answers.

### 2 · What it doesn't

- **That it won't run out of stack or memory.** A verified program can abort because of that. Since the guarantee allows it at any call, you have to **run** the program to know that it gets anywhere.
- **How long it takes, how much memory it uses** or whether it leaks a secret through the time it takes.
- **What ends up on disk.** The contract talks about system calls, not about what the disk does with them.
- **Anything at all**, if you compiled without proofs.

### 3 · What is trusted

| Piece | Why it matters |
|---|---|
| The front end | It translates your code to MIR, and the proofs are about MIR. If it gets the translation wrong, you prove a different program. |
| AnTT | It's the one that says “OK”. Its kernel is new, and no person has read it line by line. |
| The model of x86 and Linux | It's tested against the real ones, not proved. |
| The `rattle` executable | Its code generator is proved as source code, but the executable you use isn't. |
| The library's contracts | You read them, just like your own. |

The project's threat model also lists **known bugs**. It's worth [reading the original](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md).

### 4 · Contracts that mislead

This is the part that depends on you. The compiler accepts these contracts without warning:

**A name that isn't what it seems.** In a pattern, the name of a constant creates a new variable:

```rust
ensures { elim result [ Some LIMIT ↦ ⊤ | _ ↦ ⊥ ] }
```

It seems to say “the result is `Some` of the limit”. What it actually says is “the result is `Some` of something”. The right way is to name the constant:

```rust
ensures { result ≡ Some types.LIMIT }
```

**A subtraction that stops.** In the naturals, `a - b` is 0 if *b* is greater. A function that returns 0 in that case meets `ensures { result ≡ a - b }`.

**A promise that only looks at one side.** `result ≡ None → …` says nothing about what happens when the result is `Some`.

:::{important} The habit
Cover every case of the result. Say what changes and what doesn't. Then break the body of the function on purpose and check that the compiler complains.
:::

::::{div}
:class: afondo
### 5 · `unsafe`, and why it means something else here

In Rust, an `unsafe` block means “compiler, trust me”. In Rattle it means “the borrow checker can't see this, so it's proved in the logic”. `unsafe` code is verified like everything else.

```rust
#[total]
pub fn at(&self, index: usize) -> &T
    requires { index < length self.now }
    ensures { specs.IsAt self.now index result.now }
{
    unsafe { &*self.buffer.as_ptr().add(index) }
}
```

*From the official repository: [`tests/programs/vec/vec`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/vec/vec/src/lib.rt).*

The price is that you write those proofs **by hand**, in **separation logic**. It's a logic in which `P ∗ Q` doesn't just say that *P* and *Q* hold: it also says that they talk about **different** pieces of memory. That way you can change one without worrying about the other.

It's much more work, and the repository's guide for agents recommends avoiding it if you can: indices, `Slot` or the library's collections are usually enough.

### 6 · Axioms

An axiom is a fact that you accept without proving it. By default, you can't use any. If you need excluded middle or the axiom of choice, you say so in the Bazel file, and when the program is verified they're all printed.

The C functions that your program calls come in through this door: their contract is an axiom. A false one ruins **all** the guarantees, not just its own.
::::

## Connections

- In the Lean book, what you have to trust comes down to the kernel and the axioms. Here there are two more layers: the translation of the program and the model of the machine.
- In science, it's the difference between a **model** and reality: the deduction can be flawless while the model is only an approximation. The next chapter tells a famous story, about a binary search that was proved correct and still had a bug.

## What is still missing

Now you have all the pieces: contracts, goals, invariants, the measure and the habit of distrusting the statement. It's time to use them together in a program that almost everybody gets wrong the first time: [Binary search](15-project.md).

## Exercises

1. **Which layer fails?** (a) The processor has a design flaw. (b) The contract of `sort` forgets to say that the elements are kept. (c) The front end translates a `match` incorrectly.
2. **Find the gap.** `fn find(items: &[u32], key: u32) -> Option<usize> ensures { (i : ℕ) → result ≡ Some i → item_at items.now i ≡ Some key }`. What useless function meets it?
3. **Reading a verdict.** Verifying a program prints an axiom with the contract of a C function. What do you do before you trust it?

## Answers

1. (a) The model. (b) The statement. (c) The tools.
2. The one that always returns `None`. The other half is missing: if it returns `None`, the key isn't there.
3. You read that contract and check, with the C documentation, that it's true for **all** inputs and from any thread.

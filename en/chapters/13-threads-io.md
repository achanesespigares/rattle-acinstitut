---
title: Threads, input and output
subtitle: Contracts about what happens at the same time and what goes to the outside world
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

A function that adds doesn't depend on anybody. A real program does: it reads what the user types, saves to a disk that can fill up, and divides the work among several threads, each moving at its own pace.

## The question

Can you promise anything when the result depends on the outside world or on the order in which the threads move forward?

## The idea

Yes, if you choose carefully what to talk about:

- For **input and output**, the contract talks about the **history** of system calls.
- For **threads**, each lock protects some data, and you prove that no thread waits forever.

## Building it

### 1 · Copying the input to the output

`cat` is the program that copies whatever it reads. It looks trivial, but there's a trap: `write` may write **only part** of what it's given. Anyone who ignores that loses data, and only once in a while, which is the worst way to fail.

:::{tip} Predict
If you ask to write 4 bytes and the system accepts 3, what do you have to do with the one that's missing?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/13-threads-io-1.json"}
```

*The code is from the official repository: [`tests/programs/cat`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/cat/src/main.rt).*

There are three new clauses:

| Clause | It talks about |
|---|---|
| `requires io { P }` | what this program had done before the call, `io.old` |
| `always io { P }` | the history after **every** system call, `io.log` |
| `ensures io { P }` | the history when the function returns, `io.new` |

The one that makes the difference is `always io`. A `cat` may never end, because the input may never end. A promise that only held at the end would say nothing about it.

`Behind`, `Copying` and `HasFailed` aren't Rattle words: they're defined in `specs/`. `Copying` says that the output is the beginning of the input and that it's at most 4096 bytes behind.

### 2 · Two threads and a lock

A `Mutex` is a lock with data inside: to touch the data, you have to be the one holding the lock. In Rattle, you can use an ordinary `Mutex` without proving anything. It guarantees that there are never two writers at once, but not that there's never a **deadlock**: two threads, each waiting for the other's lock.

To rule that out, there are locks with a **level**, `Mutex<T, Leveled>`:

:::{important} The rule of the levels
Each lock has a number. You always take them **from the highest level to the lowest**, and you release all of them.
:::

If all the threads follow the same rule, they can't end up waiting in a circle: in a circle of waits, one of them would have to go up a level. It's a one-line argument, and it's the one the prover checks.

This is the heart of a shared counter:

```rust
while done < 50 {
    let mut guard = locked.lock();
    of_locked = guard.add_one(of_locked);
    guard.unlock();

    of_atomic = atomic.add_one(of_atomic);
    done += 1;
}
```

*From the official repository: [`tests/programs/counter`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/counter/src/main.rt).*

Two threads each count to 50 on the same two counters, one with a lock and the other atomic. `main` promises `result ≡ 200`: no count is lost and no thread waits forever.

### 3 · Total or talkative

:::{warning} You can't have both
Rattle only proves that there's no deadlock if `main` is `#[total]`. And a total `main` can't read or write, because the system may make it wait. Its only output is its exit code.
:::

It's a limit on what Rattle can express today, and its authors have it on their list of open questions.

::::{div}
:class: afondo
### 4 · `async`, canceling and pinning

Rattle has `async` and `await`. A future can be dropped halfway through, and there's a clause to say what state everything is left in if that happens: `canceled { n.new ≡ n.old }` promises that canceling leaves no trace.

Futures can't be moved once they've started. In Rust you express that with the type `Pin`. In Rattle, **pinning** is part of the language: there are `&pin mut` references.

### 5 · What a level is, up close

The level is a **ghost** argument: you write it in `proofs/Invariants.antt`, and it never makes it into the program.

```antt
abbrev pub count_on_two_threads {𝓁} : (generics : _) → count_on_two_threads-given {𝓁} generics
count_on_two_threads _ = record { with_level-locked-ghosts = record { level = some 0 } }
```

The threads' invariant also uses **shares**: each thread has a receipt, which only exists in the proof, for how much it has added. If you add the two receipts together, you get the total. It's a technique from separation logic, the same logic you use to reason about pointers.
::::

## Connections

- In the Python book, you test a program with input and output by giving it a sample file. Here you state how the output relates to the input, whatever the input is.
- The rule of the levels is an **order**, and having no circles is the same idea as a graph with no cycles.

## What is still missing

For thirteen chapters we've been saying “it's proved”. Proved by whom, about what and assuming what? The honest answer takes up a chapter: [What you have to trust](14-trust.md).

## Exercises

1. **A short write.** In pseudocode, write a `write_all` with a bug: it forgets the part that didn't get written. Which clause catches it?
2. **Levels.** There are three locks, with levels 5, 3 and 1. Which of these orders for taking them are valid? (a) 5, 1. (b) 3, 5. (c) 5, 3, 1. (d) 1.
3. **The circle.** Thread 1 holds lock A and is waiting for B. Thread 2 holds B and is waiting for A. Prove that one of them has broken the rule.

## Answers

1. `write(bytes); return Ok(())`. `ensures io` catches it: when it returns, `Behind io.new []`, “nothing is pending”, would have to hold, but whatever wasn't written is still pending.
2. (a), (c) and (d) are valid. (b) goes up from 3 to 5.
3. If thread 1 follows the rule, A's level is higher than B's. If thread 2 follows it, B's is higher than A's. They can't both be true.

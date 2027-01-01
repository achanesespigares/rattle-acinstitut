---
title: Installing it and building a crate
subtitle: What it needs, the folders and the workflow
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In the other books in the collection, all you had to do was open the browser or install a program. With Rattle there's no installer yet, and no page where you can try it: you build it from its source code.

## The question

What kind of machine do you need, what do you install and where does each file go?

## The idea

A Rattle project has separate folders for what **runs** (`src/`), what is **promised** (`specs/`) and what **proves** it (`proofs/`). Anyone who wants to use your code reads the first two. AnTT reads the third.

## Building it

### 1 · The machine

| To… | You need |
|---|---|
| use a compiler that's already built | x86-64 Linux with AVX2, 16 GiB of memory, about 10 GB of disk, `gcc`, and Bazelisk installed under the name `bazel` |
| build the compiler | All of the above, `rustup`, 32 GiB of memory and four to six hours on 12 cores |

On a Mac or on Windows, you need an x86-64 Linux machine: a server or an instance in the cloud. On a Mac with Apple Silicon, a virtual machine would have to emulate the processor and would be very slow.

```sh
git clone https://github.com/anthropics/rattle
cd rattle/rattle
(cd ../antt && rustup target add x86_64-unknown-linux-musl)
./bootstrap.sh          # four to six hours; it may go an hour without printing anything
```

The result ends up in `build/rattle`. To see that it works:

```sh
echo hello | bazel run //tests/programs/cat
```

That command proves and then runs a program that copies its input. The first time, it also checks the logic and the standard library, which takes about 5 minutes on 12 cores.

:::{tip} What does work on a laptop
**AnTT**, the proof assistant, is built separately and doesn't need as much: about 15 minutes and 9 GiB, according to its authors. With it you can write and check specifications and lemmas, which is a good part of the work in Chapters 6, 8 and 10:

```sh
cd rattle/antt
cargo build --release -p antt
```

That's how we checked the AnTT blocks in this book, except for the ones that need the Rattle compiler. AnTT's authors have only tested it thoroughly on x86-64 Linux.
:::

### 2 · The folders of a crate

A **crate** is the unit of compilation, as in Rust: a library or a program.

```
sift/
├── BUILD.bazel          the rule that builds it
├── src/
│   └── lib.rt           the code and its contracts
├── specs/
│   └── Lib.antt         the definitions that the contracts use
└── proofs/
    ├── Invariants.antt  the loop invariants
    └── Lib.antt         the proofs
```

The rule gives the name and the dependencies:

```python
load("@rattle//bazel:rules.bzl", "rattle_library")

rattle_library(name = "sift", deps = ["@rattle//library/std"])
```

The name of the rule is the name of the crate. The crate's root is `src/lib.rt` if it's a library and `src/main.rt` if it's a program, which uses `rattle_binary`.

### 3 · The workflow

```sh
bazel run //sift:sift.dev                    # checks what has changed
bazel run //sift:sift.dev -- --only small    # only what starts with “small”
bazel build //sift                           # checks the whole crate: the verdict
```

1. You write the specification, the code and its contract.
2. With `.dev` you see the open goals, each one with what's known at that point.
3. You close them one by one.
4. When `bazel build` finishes with no errors, the crate is proved. If all goes well, the build prints nothing about the proofs.

:::{warning} Without proofs there's no safety net
`rattle build --unproved` and `proved = False` skip the proofs, which is handy for trying things out quickly. But then **nothing** is guaranteed. In Rattle the operations have no checks, so even safe code can corrupt memory. In Rust that doesn't happen.
:::

::::{div}
:class: afondo
### 4 · The chicken and the egg

The Rattle compiler is written in Rattle. Who compiles the first one? AnTT, which can run programs as well as check proofs. `bootstrap.sh` goes through six stages:

| Stage | Built by | Result |
|---|---|---|
| 0 | Cargo | AnTT |
| 1 | AnTT | A slow compiler, without the prover |
| 2 | Stage 1 | The full compiler |
| 3 | Stage 2 | A development build, fast enough to run the optimizer |
| 4 | Stage 3 | An optimized build |
| 5 | Stage 4 | Another optimized build, identical **byte for byte** to the previous one |

It's a good sign that the last two match: the compiler, compiled by itself, reproduces itself exactly.
::::

## Connections

- `src/`, `specs/` and `proofs/` are the two worlds of the viewer, with the contract in between.
- The separation is like the one in a textbook: the statement, the proof and the worked exercise aren't mixed together.

## What is still missing

Writing contracts and proofs from day one is a lot. Can you start with an ordinary program and already get some guarantee? We'll see that in [Starting without proofs](03-dialect.md).

## Exercises

1. **Everything in its place.** Which folder does each of these go in: an `fn` function, the invariant of a loop, the mathematical definition of “the sum of a list”?
2. **What to read.** A classmate gives you a verified crate. What do you read to find out what it does? What can you leave unread?
3. **One command.** Write the command that checks only the functions in the crate `sift` whose names start with `find`.

## Answers

1. The function goes in `src/`. The invariant goes in `proofs/Invariants.antt`. The definition goes in `specs/`.
2. You read the contracts, `specs/`, whatever they import, and the Bazel file, where you can see the axioms and the modules without proofs. You can leave `proofs/` unread: AnTT checks it.
3. `bazel run //sift:sift.dev -- --only find`.

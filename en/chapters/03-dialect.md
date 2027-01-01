---
title: Starting without proofs
subtitle: The Rust dialect, one line that changes the rules
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

You have a Rust program that already works. It counts the words in a piece of text. This is the part that cleans up each word:

```rust
fn normalize(word: &str) -> String {
    word.chars()
        .filter(|c| c.is_alphabetic())
        .collect::<String>()
        .to_lowercase()
}
```

## The question

Do you have to rewrite all of it, with contracts, to bring it to Rattle?

## The idea

No. One line at the top of the file is enough:

```rust
#![dialect(Rust)]
```

In this **dialect**, operations behave as they do in a Rust development build: if something goes wrong, the program stops. And the compiler proves, almost always without you writing anything, that the program is **safe**.

## Building it

### 1 · A real program

The repository comes with a collection of ordinary programs, `tests/first_programs`, to which only that line has been added. This fragment is from the one that counts words:

```rust
#![dialect(Rust)]

#[derive(Debug)]
struct WordCount {
    word: String,
    count: usize,
}

fn count_words(words: &[String]) -> Vec<WordCount> {
    let mut counts: Vec<WordCount> = Vec::new();
    for word in words {
        match counts.iter_mut().find(|entry| entry.word == *word) {
            Some(entry) => entry.count += 1,
            None => counts.push(WordCount {
                word: word.clone(),
                count: 1,
            }),
        }
    }
    counts
}
```

*From the official repository: [`tests/first_programs/word_frequency`](https://github.com/anthropics/rattle/blob/main/rattle/tests/first_programs/word_frequency/src/main.rt).*

With the text that's built into it, the program's output starts like this:

```
Words: 31
Sentences: 4
Average word length: 3.94
Longest word: lighthouse
```

The same file, without the first line and compiled with Rust, gives exactly the same output.

### 2 · What has been proved, and what hasn't

:::{important} Safe doesn't mean correct
In the dialect, the verdict says that the program doesn't do anything undefined with memory. It doesn't say that the program counts correctly: it may panic, never end or print a wrong result.
:::

Of the programs in `tests/first_programs`, six end in a panic, and they're verified all the same. That isn't a contradiction: stopping in time is safe.

### 3 · The two ways to write a program

| | Rust dialect | Rattle |
|---|---|---|
| `a + b` that overflows | the program stops | you have to prove that it doesn't happen |
| `a[i]` out of bounds | the program stops | you have to prove that it doesn't happen |
| `f64` | can be NaN | you have to prove that it isn't |
| a value that goes out of scope | is destroyed | you have to allow it with `Drop` (Chapter 12) |
| contracts | can be added in an `.rt` file | can be added |

The two dialects can call each other. So a project can start out entirely in the Rust dialect and then move the part that matters most to Rattle.

### 4 · `.rs` and `.rt`

An `.rs` file is in the Rust dialect without you having to say so, but you can't write contracts in it. To add the first one, change the extension to `.rt` and put the attribute at the top.

::::{div}
:class: afondo
### 5 · The price of stopping

In the Rust dialect, every addition carries a check, just like in a Rust development build. In Rattle there's no check, because there's a proof that it isn't needed. The contract isn't just a guarantee: it also allows faster code without giving up safety.

The authors illustrate this with their zlib decompressor, which is proved from start to finish. In their measurements, which they call preliminary, it decompresses whole files about 1.5 times as fast as libdeflate, the fastest unverified library in their comparison.
::::

## Connections

- `#![dialect(Rust)]` puts you on the first rung of the ladder from Chapter 1: memory safety.
- Something similar happens in Python: if `items[10]` is out of range, the program stops with an `IndexError`. That's safe, and it's also a failure that the user sees.

## What is still missing

We know that the program won't do anything dangerous. We want to know that it will do what it should. For that, you have to say exactly what “what it should” means, in a place where the compiler will read it: [Contracts](04-contracts.md).

## Exercises

1. **Safe or correct?** A function `max` in the Rust dialect always returns 0. Does the compiler accept it?
2. **Where it stops.** In the Rust dialect, what does `let v = [1, 2, 3]; v[i]` do when `i` is 3? What about in Rattle?
3. **The order of migration.** A program reads a file, calculates the payroll and prints it. Which part would you move to Rattle first, with contracts?

## Answers

1. Yes. It's safe: it doesn't touch any memory it shouldn't. Nothing shows that it's incorrect, because nobody has said what it was supposed to do.
2. In the Rust dialect, the program stops at runtime, because the valid indices are 0, 1 and 2. In Rattle it doesn't even compile until you prove that `i` is less than 3.
3. The calculation: it's where a mistake costs the most, it doesn't depend on the outside world and you can state clearly what it should return.

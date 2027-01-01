---
title: What has been checked, and how
subtitle: Where each block of code comes from
---

This book is about proving things, so it has to say what has been proved and what hasn't.

## The versions

Everything refers to the repository [anthropics/rattle](https://github.com/anthropics/rattle), at revision `3237c14` of December 17, 2026, read on December 22. It's a research preview: according to its own documentation, the syntax of contracts is still changing.

## What has gone through AnTT

AnTT was built from that revision. With it, we checked the seven files of the original edition, in Spanish, with the definitions, the lemmas and the answers from Chapters 4, 5, 6, 8, 9, 10, 11 and 15: **48 declarations accepted and none rejected**. The ones in this edition, in `en/antt/src`, are those same files with the names and the comments changed. A program checks that the change of names is one-to-one, so it doesn't affect what is proved. But AnTT hasn't been run again on the English files.

The panels of the viewers in Chapters 8 and 10, labeled “real output”, are what AnTT answered to each version of the proof in the Spanish edition. The long explanations have been trimmed, and the names have been changed in the same way.

The AnTT blocks about goals that the compiler generates (the ones that mention `needs`, `given` or `known`) can't be checked without the compiler. They're from the official repository, except for the `Invariants.antt` in Chapter 15 and the line with `ruleset` in Chapter 10, which are modeled on the repository's.

## What has gone through Rust

Most of the book's own programs have a version in ordinary Rust in `en/rust/programs.rs`, and the results match the ones in the text. Four are missing: `add`, `capped_sum`, the method `next` of `Even` and the `max` that returns 255. `middle` has been tested with every allowed pair of `u8`s. The version that overflows stops in a development build and returns 22 in an optimized build, as Chapter 1 says.

The program from the repository quoted in Chapter 3, without its first line, compiles with Rust and prints exactly the output that its authors keep next to it.

## What hasn't been checked

**No Rattle program written for this book has been compiled with `rattle`.** Building the compiler takes 32 GiB of memory and four to six hours on 12 cores, and the machine the book was prepared on wasn't up to it. These are the programs:

| Chapter | The book's own code |
|---|---|
| 0 and 4 | `double`, the `max` that returns 255 |
| 5 | `middle` in its two versions, `add`, `capped_sum` |
| 7 | `add_one` and `eight` |
| 11 | the method `next` of `Even` |
| 12 | `Ticket` |
| 15 | `search` |

They follow the official guide and examples, but there may be details that the compiler wants written differently. If you have a suitable machine, compiling them is a good first exercise.

In the viewers, the column “What runs” comes from simulating the program. The column “What is proved” applies the rules of the official guide, with names chosen to be easy to read. It isn't the compiler's output.

## How to repeat it

Run the commands from the folder of this book's repository. The second line goes back to the revision the book was made with:

```sh
git clone https://github.com/anthropics/rattle
git -C rattle checkout 3237c14
(cd rattle/antt && cargo build --release -p antt)
export ANTT=$PWD/rattle/antt
sh en/check.sh                    # AnTT and Rust
python3 en/construye.py           # the viewers
python3 en/construye.py --antt    # the panels with the real output
```

## Sources

- [Rattle guide](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md) and [reference](https://github.com/anthropics/rattle/blob/main/rattle/docs/REFERENCE.md)
- [Threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md)
- [Introduction to AnTT](https://github.com/anthropics/rattle/blob/main/antt/docs/primer.md)
- [Rattle skill](https://github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md), written for agents and very useful for people too

The code quoted from the repository is © 2026 Anthropic PBC, under the [Apache 2.0](https://github.com/anthropics/rattle/blob/main/LICENSE) license.

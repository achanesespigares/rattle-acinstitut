---
title: Contracts
subtitle: What is asked for and what is promised
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In mathematics, a theorem has two parts: hypotheses and conclusion. “If *f* is continuous on [*a*, *b*] and changes sign, then it has a root.” Whoever **uses** the theorem checks the hypotheses and walks away with the conclusion. Whoever **proves** it starts from the hypotheses and reaches the conclusion.

## The question

Can you write a function that way? What changes for whoever calls it and for whoever writes it?

## The idea

A **contract** is those two parts, written next to the function.

| Clause | Read it as | Whoever **calls** the function | Whoever **writes** the function |
|---|---|---|---|
| `requires { P }` | “I need *P*” | proves it | takes it as known |
| `ensures { Q }` | “I promise *Q*” | takes it as known | proves it |

The table is symmetric: what one side proves, the other side receives.

## Building it

### 1 · A promise

```rust
#[total]
pub fn max(x: u8, y: u8) -> u8
    ensures { result ≡ specs.larger x y }
{
    if x < y { y } else { x }
}
```

*From the official repository: [`tests/programs/separate/a`](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/separate/a/src/lib.rt).*

- `result` is what the function returns.
- `≡` means “is equal to”. It isn't the program's `==`, which calculates `true` or `false`: it's the equality of mathematics, something you prove.
- `specs.larger` is a definition from the crate itself, written in AnTT in the `specs/` folder.
- In AnTT, functions are applied **without parentheses**: `larger x y`, not `larger(x, y)`.
- `#[total]` also promises that the function ends and doesn't panic.

And this is `larger`, in `specs/Lib.antt`:

```antt
abbrev pub larger : ℕ → ℕ → ℕ
larger x y = cond (ltb x y) y x
```

The first line says that `larger` takes two natural numbers and gives back another. The second says that if *x* < *y*, the value is *y*, and if not, it's *x*.

:::{tip} Predict
With *x* = 3 and *y* = 7, the program goes through one branch of the `if`. How many does the proof have to go through?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/04-contracts-1.json"}
```

### 2 · A condition

`double` only works if twice the number fits in a `u8`:

```rust
#[total]
pub fn double(n: u8) -> u8
    requires { n < 128 }
    ensures { result ≡ 2 * n }
{
    n + n
}
```

Anyone who calls it with a literal doesn't have to do anything: 21 < 128 is proved automatically. Anyone who calls it with a variable will have to know something about that variable. For example, inside an `if`:

```rust
if age < 128 {
    double(age)
} else {
    255
}
```

In the first branch we know that `age < 128`, and that's enough.

:::{important} The contract doesn't run
Nothing checks the `requires` while the program runs. There's no hidden `if`. If the call weren't proved, there would be no program.
:::

### 3 · The numbers in a contract are actual numbers

Inside the braces of a clause, a `u8` is a **natural number**, without the limit of 255. That's why `2 * n` never overflows in the contract, even though `n + n` can do so in the program. This lets you say what the result should be and compare that with what you actually get.

| In the program | In the contract |
|---|---|
| `u8`, `u32`, `usize`… | ℕ, the naturals |
| `i32`, `i64`… | ℤ, the integers, with their own operators: `x <ℤ pos 100` |
| `bool` | `Bool`; to state that it's true, `b ≡ true` |
| `Vec<T>`, `[T; N]` | the list of its elements |

The symbols of logic: `×` is “and”, `⊎` is “or”, `→` is “implies”.

### 4 · A weak promise gets proved too

Look at this contract:

```rust
#[total]
pub fn max(x: u8, y: u8) -> u8
    ensures { x ≤ result }
{
    255
}
```

The function meets it: 255 isn't less than any `u8`. But it almost never returns the maximum of *x* and *y*. The compiler has proved exactly what it was asked to prove.

A contract that determines the maximum needs three things: that the result isn't less than *x*, that it isn't less than *y* and that it's one of the two. In AnTT you can check that this leaves only one possible result:

```antt
pub no-other-maximum
    : (x y r : ℕ) → x ≤ r → y ≤ r → (r ≡ x) ⊎ (r ≡ y) → r ≡ larger x y
no-other-maximum x y r px py one = grind
```

It reads: for all *x*, *y* and *r*, if *x* ≤ *r*, *y* ≤ *r* and *r* is one of the two, then *r* is `larger x y`. The word `grind` is a tactic that looks for the proof on its own.

::::{div}
:class: afondo
### 5 · The attributes, one by one

| You write | It promises |
|---|---|
| nothing | There's no undefined behavior, and the function does no input or output of its own. It may panic or never end. |
| `#[never_panics]` | It doesn't panic. |
| `#[total]` | It doesn't panic, and it ends, as long as no thread is starved. |
| `#[unconfined]` | The opposite: it **allows** input and output, such as `println!`. |

`#![total]`, with an exclamation mark and at the top of the file, applies to the whole crate, and `#[partial]` exempts one function from it.

A total function does no input or output, because a system call may keep waiting forever. That's why a `main` that uses `println!` can't be total or promise anything. The usual thing is to put the contract on a separate function and let `main` call it and do the printing.

No attribute rules out running out of stack. It's a known limit, and it comes back in Chapter 14.
::::

## Connections

- In the Lean book, you prove `h : p → q` with `intro` and use it with `apply`. A `requires` with its `ensures` is that same arrow: `requires` goes on the left and `ensures` goes on the right.
- The equality `≡` is Lean's `=`, and the program's `==` is Lean's `decide`.

## What is still missing

We've said that `n + n` “can overflow” and that you have to prove that it doesn't. Which other operations ask for something? More than you might think: [Operators that need a proof](05-operators.md).

## Exercises

1. **Who proves it?** `fn root(n: u32) -> u32 requires { 0 < n }`. Who proves that `n` is positive?
2. **Write the contract.** Take a function `min(x: u8, y: u8) -> u8`. Write three `ensures` clauses that determine the result.
3. **Too easy.** What's the shortest function that meets `ensures { result ≤ x }` for an `x: u8` and is completely useless?
4. **The impossible contract.** What happens with a function that has `requires { 1 ≡ 2 }`? Can you write it? Can you call it?

::::{div}
:class: afondo
5. **A redundant attribute.** Do you need to write `#[never_panics]` on a function that's already `#[total]`?
::::

## Answers

1. Whoever calls it. Inside `root`, it's taken as known.
2. ```rattle
   ensures at_most_x { result ≤ x }
   ensures at_most_y { result ≤ y }
   ensures is_one { (result ≡ x) ⊎ (result ≡ y) }
   ```
   Each clause can have a name, which makes the goals easier to read.
3. The one that always returns `0`.
4. You can write it, and inside it you can prove anything at all, because you start from something false. But nobody will be able to call it: nobody can prove that 1 is equal to 2. In logic this is known as “from a falsehood, anything follows”.

::::{div}
:class: afondo
5. No. `#[total]` already says that it doesn't panic.
::::

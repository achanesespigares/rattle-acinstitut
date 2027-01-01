---
title: "Project: binary search"
subtitle: A whole crate, from the statement to the proof
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

You're looking up a word in a paper dictionary. You open it in the middle, see whether you've gone too far and repeat with whichever half the word must be in. With a million pages, you'd only need to open it twenty times.

In the eighties, Jon Bentley used to assign this problem in his courses for professional programmers. He says in *Programming Pearls* that, with a couple of hours to do it, only one in ten got it right. There are four places to go wrong: the midpoint, the `<` or `<=`, the `mid + 1` and what happens if the word isn't there.

And the story has a second act. Bentley himself **proved** in the book that his version was correct, and it had the midpoint bug. His proof used integers with no limit, and the ones in a computer do have one. Joshua Bloch, who had carried that same bug into the Java library, [told the story twenty years later](https://research.google/blog/extra-extra-read-all-about-it-nearly-all-binary-searches-and-mergesorts-are-broken/).

## The question

Can we write binary search in a way that makes those four mistakes **impossible**?

## The idea

Always follow the same order: first what correct means, then the program, after that the invariant and finally the proof.

## Building it

### 1 · What correct means

We need two definitions, in `specs/Lib.antt`. The first says what a sorted list is:

```antt
abbrev pub IsSorted : List ℕ → Type 0
IsSorted xs = (i j a b : ℕ) → i ≤ j → get_elem? xs i ≡ some a → get_elem? xs j ≡ some b → a ≤ b
```

It reads: if `i` doesn't come after `j`, the element at `i` isn't greater than the one at `j`. `get_elem? xs i` gives `some` of the element, or `none` if the position doesn't exist.

The second is the key idea from the dictionary: **the word isn't anywhere outside the range I have left**.

```antt
abbrev pub Outside : (xs : List ℕ) (key low high : ℕ) → Type 0
Outside xs key low high =
    ((j : ℕ) → j < low → get_elem? xs j ≢ some key)
    × ((j : ℕ) → high ≤ j → get_elem? xs j ≢ some key)
```

### 2 · The program and its contract

This is `src/lib.rt`:

```rust
#![targets("x86_64-linux")]

ghost { from native.List use get_elem? as item_at };

#[total]
pub fn search(items: &[u32], key: u32) -> Option<usize>
    requires { specs.IsSorted items.now }
    ensures hit { (i : ℕ) → result ≡ Some i → item_at items.now i ≡ Some key }
    ensures miss { result ≡ None → (i : ℕ) → item_at items.now i ≢ Some key }
{
    let mut low = 0;
    let mut high = items.len();
    while low < high {
        let mid = low + (high - low) / 2;
        if items[mid] == key {
            return Some(mid);
        }
        if items[mid] < key {
            low = mid + 1;
        } else {
            high = mid;
        }
    }
    None
}
```

- The first line says that the crate only compiles for 64-bit Linux. Without it, every goal would also have to hold for a 32-bit `usize`.
- `hit` and `miss` are the **two halves** of the promise. Exercise 2 in Chapter 14 shows what happens if one is missing.

:::{tip} Predict
If you search for 23 in `[2, 5, 8, 12, 16, 23, 38]`, how many passes does the loop make?
:::

```{anywidget} ../widgets/dosmundos.mjs
{"archivo":"datos/pasos/15-project-1.json"}
```

### 3 · The invariant and the measure

This is `proofs/Invariants.antt`, without the `use` lines at the top:

```antt
abbrev pub search {𝓁} : search-given {𝓁, _}
search = record {
  loop-low = λ now. Outside now.items.now now.key now.low now.high × (now.high ≤ length now.items.now);
  loop-low-measure = λ now. now.high - now.low;
}
```

- The loop is called `low` because that's the first variable in its condition.
- The second part, `high ≤ length`, looks like a detail. Without it, you can't prove that `items[mid]` is in bounds.

### 4 · The lemmas

Each of the two branches that shorten the range has its own lemma, and so do the entry and the exit. **At the start**, nothing has been thrown away:

```antt
pub at_start : (xs : List ℕ) (key : ℕ) → Outside xs key 0 (length xs)
at_start xs key = (λ j before. absurd omega, λ j after. grind (get_elem?-eq-none, after))
```

**If the middle element is less than the key**, you throw away everything up to and including it:

```antt
pub drop_left : (xs : List ℕ) (key low high mid m : ℕ)
    → IsSorted xs → get_elem? xs mid ≡ some m → m < key
    → Outside xs key low high → Outside xs key (mid + 1) high
drop_left xs key low high mid m sorted is_m small out =
    (λ j before found. omega (sorted j mid key m omega found is_m), out.1)
```

The proof is the one you'd give out loud. Suppose the key is at some position `j` before `mid + 1`. Since the list is sorted, the key isn't greater than `m`. But `m < key`. That's a contradiction.

**If the middle element is greater**, you do the same on the other side, with `drop_right`. And **at the end**, when the range is empty, there's nowhere left for the key to be:

```antt
pub not_there : (xs : List ℕ) (key low high : ℕ)
    → Outside xs key low high → high ≤ low → (j : ℕ) → get_elem? xs j ≢ some key
not_there xs key low high out empty j = grind (out.0 j, out.1 j)
```

We still have to prove that the range **gets shorter** in both branches: that's the measure. `omega` closes both cases. This is the one that goes with `drop_left`:

```antt
pub shorter_left : (low high : ℕ) → low < high → high - (low + (high - low) / 2 + 1) < high - low
shorter_left low high h = omega
```

### 5 · The four mistakes, one by one

| Mistake | Which goal doesn't close |
|---|---|
| `mid = (low + high) / 2` | That the sum fits, if the indices are 32-bit, as in Java, and the list is enormous. Here it always fits: no list is long enough to make it overflow. |
| `while low <= high` | `items[mid]` may be out of bounds: for example, with an empty list. |
| `low = mid` instead of `mid + 1` | The measure: with `high = low + 1`, `mid` is `low` and the range doesn't get shorter. |
| returning `Some(low)` if the key isn't there | `hit`: that element isn't the key. |

:::{important} What has been checked here
The lemmas in this chapter have gone through AnTT. The program, in its Rust version, finds the seven elements of the example and doesn't find four other values that aren't there. The complete crate **has not been compiled with `rattle`**: it may need some adjustment when the pieces are put together. Chapter 17 has the details.
:::

::::{div}
:class: afondo
### 6 · Connecting the lemmas to the program

The lemmas go in `proofs/Lib.antt` and are added to the default tactic. Whatever the tactic doesn't close, you answer by name. For `miss`, for example, the compiler would generate a goal whose name ends in `clause-miss`, and the answer would use `not_there` with the invariant on exit from the loop, `known.loop-low.invariant`.

You work the way you did in Chapter 2: run `.dev`, read the first open goal, copy the names it prints and repeat. You **don't guess** the names: you copy them.

### 7 · The library's version

Rattle's library comes with its own `binary_search`, for any type with an order. Its contract separates two promises: that the index is in bounds, always, and that it finds what it should, **if** the list is sorted.

```rust
pub fn binary_search(self, item: &T) -> Result<usize, usize>
where
    T: Ord,
    ensures in_bounds {
        elim result [ Ok index ↦ index < length self.now | Err index ↦ index ≤ length self.now ]
    }
    ensures finds {
        specs.cmp.IsSorted T-Ord.cmp self.now
        → specs.search.Finds (λ x. T-Ord.cmp x item.now) self.now result
    }
```

*From the official repository: [`library/core/src/slice/search.rt`](https://github.com/anthropics/rattle/blob/main/rattle/library/core/src/slice/search.rt).*

It's a different design decision from ours: it has no `requires`, so you can call it with an unsorted list. Nothing bad happens, but it doesn't promise to find anything either.
::::

## Connections

- The midpoint comes from **Chapter 5**, the two promises from **Chapter 4**, the invariant and the measure from **Chapter 9** and the habit of breaking the program on purpose from **Chapter 14**.
- In calculus, the **bisection method** is this same program with real numbers: the invariant is that the sign changes within the range, and the intermediate value theorem plays the part of the sorted list.

## What is still missing

Binary search throws away half of the list at each step, so it makes few passes. But nowhere in the contract does it say that it's **fast**. A program that goes through the whole list would meet the contract just as well. Today, Rattle can't promise how long a program takes. Its authors don't include that in what Rattle guarantees, and it's a good question to think about next.

## Exercises

1. **By hand.** Make the table of `low`, `high` and `mid` when you search for 3 in `[2, 5, 8, 12, 16, 23, 38]`.
2. **Unsorted.** Remove the `requires`. Which lemmas can you no longer use? Give a list of three elements on which the program fails.
3. **The first occurrence.** With repeated elements, `search` can return any of them. Write the `ensures` of a version that returns the first one.
4. **Counting passes.** What's the largest number of passes it can make with 7 elements? What about with a million?

::::{div}
:class: afondo
5. **`drop_right`.** Write its statement without looking at the code in the book, and explain its proof in words.
::::

## Answers

1. | Pass | `low` | `high` | `mid` | `items[mid]` | What's kept |
   |---|---|---|---|---|---|
   | 1 | 0 | 7 | 3 | 12 | the left side |
   | 2 | 0 | 3 | 1 | 5 | the left side |
   | 3 | 0 | 1 | 0 | 2 | the right side |
   | end | 1 | 1 | | | empty range: `None` |
2. `drop_left` and `drop_right`, which need the list to be sorted. Take `[5, 1, 2]` and key 5: the middle element is 1, which is less than 5, so you throw away the left side, which is where the key was.
3. You add a promise that the key doesn't appear any earlier:
   ```rust
   ensures first { (i : ℕ) → result ≡ Some i → (j : ℕ) → j < i → item_at items.now j ≢ Some key }
   ```
4. With 7, it makes three: in the worst case the range goes from 7 to 3, then to 1 and then to 0. With a million, it makes twenty, because 2²⁰ is 1,048,576.

::::{div}
:class: afondo
5. ```antt
   pub drop_right : (xs : List ℕ) (key low high mid m : ℕ)
       → IsSorted xs → get_elem? xs mid ≡ some m → key < m
       → Outside xs key low high → Outside xs key low mid
   drop_right xs key low high mid m sorted is_m large out =
       (out.0, λ j after found. omega (sorted mid j m key after is_m found))
   ```
   If the key were at some position `j` from `mid` on, it couldn't be less than `m`, because the list is sorted. But `key < m`.
::::

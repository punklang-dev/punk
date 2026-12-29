# 2. Language Basics

`punk` combines clean, readable syntax with direct 64-bit integer machine semantics. Everything compiles straight to x86-64 registers and stack slots.

---

## Comments

Single-line comments start with `//`:

```punk
// This is a comment
let x = 10 // Inline comment
```

---

## Variables & Mutability

Variables are **immutable by default** (`let`). To allow reassignment, mark them with `let mut`:

```punk
let max_hp = 100          // Immutable
let mut hp = max_hp       // Mutable
hp = hp - 25
hp += 10                  // Compound assignment: +=, -=, *=, /=
println("HP = {}", hp)    // HP = 85
```

### Core Scalar Type: `i64`

The primary numeric type in `punk` is the 64-bit signed integer **`i64`**. Booleans (`true` = `1`, `false` = `0`) and ASCII/UTF-8 bytes are also represented cleanly as `i64` values, making bitwise math, indexing, and system calls frictionless.

---

## Operators

| Category | Operators | Example |
|---|---|---|
| Arithmetic | `+`, `-`, `*`, `/`, `%` | `let rem = 17 % 5` |
| Comparison | `==`, `!=`, `<`, `<=`, `>`, `>=` | `if x >= 10 { ... }` |
| Logical | `&&`, `||`, `!` | `if a > 0 && !done { ... }` |
| Bitwise | `&`, `|`, `^`, `<<`, `>>` | `let rgb = (r << 16) | (g << 8) | b` |
| Compound Assign | `+=`, `-=`, `*=`, `/=` | `total += item` |

> **Note on array elements:** Compound assignment (`+=`) applies to local variables. For vector elements, write the explicit form: `counts[i] = counts[i] + 1`.

---

## Printing Output

Use `println(...)` with `{}` placeholders to print integers and text:

```punk
let a = 7
let b = 6
println("Result: {} * {} = {}", a, b, a * b)
```

---

## Control Flow

### `if` / `else if` / `else`

`if` is a **statement** (not an expression):

```punk
let score = 88
let mut grade = 0

if score >= 90 {
    println("Grade: A")
    grade = 4
} else if score >= 80 {
    println("Grade: B")
    grade = 3
} else {
    println("Grade: C or below")
    grade = 2
}
```

### `while` Loops

Use `while` for general loops, non-zero ranges, or condition-driven iteration:

```punk
let mut n = 10
while n > 0 {
    println("Countdown: {}", n)
    n -= 1
}
```

Use `break` to exit a loop early and `continue` to jump to the next iteration:

```punk
let mut i = 0
while i < 20 {
    i += 1
    if i % 2 == 0 { continue }
    if i > 9 { break }
    println("Odd: {}", i)
}
```

### `for` Loops

Use `for i in 0..n` for zero-based counted loops (where `n` is a literal or variable):

```punk
let limit = 5
let mut sum = 0
for i in 0..limit {
    sum += i
}
println("Sum 0..4 = {}", sum) // 10
```

> **Tip:** When iterating from a non-zero start or a complex expression like `a + b`, use a `while` loop (`let mut i = start; while i < a + b { ...; i += 1 }`).

---

## Next Steps

Continue to [Chapter 3: Functions & Modules](03-functions-and-modules.md).

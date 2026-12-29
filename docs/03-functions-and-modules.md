# 3. Functions, References & Modules

Real programs in `punk` are built from small, composable functions organized across multiple `.pnk` files.

---

## Defining Functions

Every function declares its parameter types and return type (`i64` or `void`):

```punk
fn add(a: i64, b: i64) -> i64 {
    return a + b
}

fn log_pair(x: i64, y: i64) -> void {
    println("({}, {})", x, y)
}

fn main() -> i64 {
    let s = add(19, 23)
    log_pair(s, s * 2)
    return 0
}
```

### Recursion

Functions can call themselves directly. Because `punk` uses the native x86-64 hardware call stack, recursion is fast and predictable:

```punk
fn gcd(a: i64, b: i64) -> i64 {
    if b == 0 { return a }
    return gcd(b, a % b)
}

fn main() -> i64 {
    println("gcd(1071, 462) = {}", gcd(1071, 462)) // 21
    return 0
}
```

---

## Passing Vectors by Reference (`&VecI64` / `&mut VecI64`)

Vectors (`VecI64`) are passed by reference so no copying occurs:

- **`&VecI64`** — Read-only borrow. The callee can inspect length (`vec_len(v)`) and read elements (`v[i]`).
- **`&mut VecI64`** — Mutable borrow. The callee can modify elements (`v[i] = ...`), push (`vec_push(v, x)`), pop (`vec_pop(v)`), or clear (`vec_clear(v)`).

```punk
fn sum_vec(nums: &VecI64) -> i64 {
    let n = vec_len(nums)
    let mut total = 0
    for i in 0..n {
        total += nums[i]
    }
    return total
}

fn double_in_place(nums: &mut VecI64) -> void {
    let n = vec_len(nums)
    for i in 0..n {
        nums[i] = nums[i] * 2
    }
}

fn main() -> i64 {
    let mut data = vec_new()
    vec_push(&mut data, 10)
    vec_push(&mut data, 20)
    vec_push(&mut data, 30)

    println("Before: {}", sum_vec(&data)) // 60
    double_in_place(&mut data)
    println("After:  {}", sum_vec(&data)) // 120
    return 0
}
```

> **Rule of thumb:** Inside a function that already received `v: &mut VecI64`, pass `v` directly when forwarding to another helper (e.g., `vec_push(v, 5)`). At the call site where `data` is a local variable, pass `&data` or `&mut data`.

---

## Multi-File Modules (`import`)

Split large applications cleanly into focused `.pnk` modules using `import`:

```punk
// math_utils.pnk
fn clamp(x: i64, lo: i64, hi: i64) -> i64 {
    if x < lo { return lo }
    if x > hi { return hi }
    return x
}
```

```punk
// main.pnk
import "math_utils.pnk"

fn main() -> i64 {
    println("clamped = {}", clamp(150, 0, 100)) // 100
    return 0
}
```

### Real-World Example: `punkWeb` Architecture

The `punkWeb 1.0` browser uses `import` to separate 10 independent modules cleanly:
```punk
import "font.pnk"    // SDF vector typography
import "net.pnk"     // DNS + TLS 1.3 + HTTP/1.1
import "png.pnk"     // DEFLATE + PNG decoder
import "jpeg.pnk"    // Baseline JPEG decoder
import "css.pnk"     // CSS parser
import "dom.pnk"     // HTML5 DOM tree & CSS cascade
import "svg.pnk"     // Vector SVG rasterizer
import "js.pnk"      // JavaScript interpreter
import "layout.pnk"  // Box Model, Flexbox & Tables
```

The compiler resolves and merges all imported modules into a single static ELF64 binary with zero linker overhead.

---

## Next Steps

Continue to [Chapter 4: Data Structures & Memory](04-data-structures-and-memory.md).

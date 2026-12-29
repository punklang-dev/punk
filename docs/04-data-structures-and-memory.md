# 4. Data Structures & Memory Model

`punk` has **no Garbage Collector** and **no `libc` `malloc`**. Dynamic storage is provided by fast, contiguous, kernel-backed `VecI64` buffers.

---

## Dynamic Vectors (`VecI64`)

A `VecI64` is a growable contiguous array of 64-bit integers.

### Creation

```punk
let mut items = vec_new()           // Empty vector
let mut grid  = vec_filled(100, 0)  // 100 elements initialized to 0
```

> **Note:** `vec_filled(len, val)` is used in `let` declarations. To resize or reset an existing vector, call `vec_clear(&mut v)` and push elements.

### Core Operations

| Operation | Description |
|---|---|
| `vec_push(&mut v, val)` | Append `val` to the end of `v`. |
| `vec_pop(&mut v)` | Remove and return the last element of `v`. |
| `vec_len(&v)` | Return the current number of elements. |
| `vec_clear(&mut v)` | Reset length to `0` (retains capacity for fast reuse). |
| `v[i]` / `v[i] = val` | Direct O(1) indexed read/write. |
| `vec_get(&v, i)` | Safe indexed read helper. |

---

## Byte Strings (`bytes("...")`)

Text, network packets, file paths, and HTML buffers are represented as `VecI64` of byte values (`0..255`). Create a byte buffer from a string literal using `bytes("...")`:

```punk
let msg = bytes("punk!")
println("Length: {}", vec_len(&msg)) // 5
println("First byte (ASCII 'p'): {}", msg[0]) // 112
```

### String Pool Pattern (Zero Allocation Slicing)

Instead of allocating thousands of tiny heap strings, high-performance `punk` programs (like `punkWeb`'s DOM, CSS, and JS engines) store all text in one flat `pool: VecI64` and represent each string by two integers: `(start, len)`.

```punk
fn pool_add(pool: &mut VecI64, src: &VecI64, starts: &mut VecI64, lens: &mut VecI64) -> i64 {
    let id = vec_len(starts)
    let st = vec_len(pool)
    let n = vec_len(src)
    for i in 0..n {
        vec_push(pool, src[i])
    }
    vec_push(starts, st)
    vec_push(lens, n)
    return id
}
```

This pattern achieves **O(1) clearing**, **zero fragmentation**, and **maximum CPU cache locality**.

---

## Structure of Arrays (SoA)

In `punk`, collections of entities (enemies in DOOM, DOM nodes in `punkWeb`, tasks in a scheduler) are modeled as **Structure of Arrays (SoA)** — parallel `VecI64` columns indexed by an integer `id`:

```punk
// Instead of an array of structs:
// Entity { x, y, hp, alive }
// Use parallel cache-friendly columns:
let mut ent_x     = vec_new()
let mut ent_y     = vec_new()
let mut ent_hp    = vec_new()
let mut ent_alive = vec_new()

// Spawn entity 0
vec_push(&mut ent_x, 120)
vec_push(&mut ent_y, 80)
vec_push(&mut ent_hp, 100)
vec_push(&mut ent_alive, 1)

// Update all entities in a tight, cache-linear loop
let count = vec_len(&ent_x)
for id in 0..count {
    if ent_alive[id] == 1 {
        ent_x[id] = ent_x[id] + 1
    }
}
```

### Why SoA Fits `punk`
1. **CPU Cache Friendly**: Iterating over `ent_x` loads pure contiguous 64-bit integers into L1 cache lines.
2. **Zero GC Pauses**: No object headers, no reference counting, no stop-the-world collector.
3. **Instant Reset**: Clearing an entire scene or DOM tree is just `vec_clear` on each column.

---

## Next Steps

Continue to [Chapter 5: Systems, Syscalls & Networking](05-systems-and-syscalls.md).

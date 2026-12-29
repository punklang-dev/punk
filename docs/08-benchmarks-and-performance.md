# 8. Benchmarks, Performance Tips & Current Quirks

---

## Official 4-Category Benchmark Suite

`punk` compiles directly to tight x86-64 machine code with **zero `libc`**, **zero GC pauses**, and **zero runtime overhead**.

All results below were measured on the same Linux x86-64 machine comparing **`punk`** against **`C (gcc -O3)`**, **`C (clang -O3)`**, **`C++ (g++ -O3)`**, **`Rust (rustc -O3)`**, **`Java (OpenJDK)`**, **`Node.js (V8)`**, and **`Python 3`**, with exact verified outputs and kernel-measured Peak RSS (`vfork()` + `wait4()` `ru_maxrss`).

You can reproduce the 4-category suite yourself at any time:

```bash
python3 benchmarks/run_benchmarks.py
```

---

### Core Compute Sweep (4/4 #1 — Total Runtime)

| Language | `fib(38)` | `Quicksort 50k` | `Sieve 100k×30` | `LCG 50M` | **Total** |
|---|---:|---:|---:|---:|---:|
| **`punk`** 🏆 | **30.02 ms** | **2.81 ms** | **5.14 ms** | **0.21 ms** | **38.18 ms** |
| `C (clang -O3)` | 80.07 ms | 3.19 ms | 5.52 ms | 11.72 ms | 100.50 ms |
| `Rust (rustc -O3)` | 85.56 ms | 3.56 ms | 8.33 ms | 12.15 ms | 109.60 ms |
| `C (gcc -O3)` | 45.88 ms | 3.68 ms | 5.43 ms | 55.73 ms | 110.72 ms |
| `C++ (g++ -O3)` | 48.03 ms | 3.57 ms | 5.69 ms | 55.66 ms | 112.95 ms |
| `Java (OpenJDK)` | 147.94 ms | 57.13 ms | 46.36 ms | 77.67 ms | 329.10 ms |
| `Node.js (V8)` | 311.64 ms | 70.86 ms | 67.75 ms | 108.03 ms | 558.28 ms |
| `Python 3` | 2,937.12 ms | 121.95 ms | 101.93 ms | 3,843.35 ms | 7,004.35 ms |

---

### Category 1 — Identical Algorithms (CLBG Style: N-Queens 12, `out=14200`)

| Language | Runtime | Peak RSS | Compile Time | Binary Size |
|---|---:|---:|---:|---:|
| **`punk`** | 8.46 ms | **1,208 KB** 🏆 | **1.3 ms** 🏆 | **1,589 B** 🏆 |
| `C (clang -O3)` | **5.47 ms** | 1,512 KB | 54.1 ms | 16,024 B |
| `C++ (g++ -O3)` | 5.88 ms | 1,392 KB | 66.9 ms | 16,000 B |
| `Rust (rustc -O3)` | 6.19 ms | 1,668 KB | 79.8 ms | 4,507,408 B |
| `C (gcc -O3)` | 6.46 ms | 1,504 KB | 61.9 ms | 15,984 B |
| `Java (OpenJDK)` | 27.71 ms | 44,652 KB | 274.5 ms | 613 B (`.class`) |
| `Node.js (V8)` | 59.12 ms | 45,708 KB | — | — |
| `Python 3` | 150.64 ms | 9,252 KB | — | — |

---

### Category 2 — Loop & Arithmetic Microbenchmarks (Mandelbrot 400×400 Q12, `out=41929`)

| Language | Runtime | Peak RSS | Compile Time | Binary Size |
|---|---:|---:|---:|---:|
| **`punk`** | 8.53 ms | **1,280 KB** 🏆 | **1.6 ms** 🏆 | **1,579 B** 🏆 |
| `C (clang -O3)` | **6.99 ms** | 1,496 KB | 50.7 ms | 15,992 B |
| `C (gcc -O3)` | 7.07 ms | 1,536 KB | 28.2 ms | 15,952 B |
| `Rust (rustc -O3)` | 8.01 ms | 1,796 KB | 74.1 ms | 4,507,376 B |
| `C++ (g++ -O3)` | 8.12 ms | 1,388 KB | 36.4 ms | 15,960 B |
| `Java (OpenJDK)` | 31.19 ms | 44,424 KB | 294.5 ms | 777 B (`.class`) |
| `Node.js (V8)` | 64.61 ms | 46,044 KB | — | — |
| `Python 3` | 855.40 ms | 9,332 KB | — | — |

---

### Category 3 — Memory Management & GC Stress (500 × 10k ints = 5M ops, `out=26245000000`)

| Language | Runtime | Peak RSS | GC Pauses | Compile Time |
|---|---:|---:|---|---:|
| **`punk`** | 9.15 ms | **1,140 KB** 🏆 | **0 (Deterministic)** | **1.6 ms** 🏆 |
| `C (gcc -O3)` | **2.50 ms** | 1,412 KB | 0 (Manual) | 40.9 ms |
| `C++ (g++ -O3)` | 2.61 ms | 1,592 KB | 0 (RAII) | 49.5 ms |
| `C (clang -O3)` | 2.72 ms | 1,624 KB | 0 (Manual) | 61.3 ms |
| `Rust (rustc -O3)` | 2.84 ms | 2,076 KB | 0 (RAII) | 81.5 ms |
| `Java (OpenJDK)` | 36.96 ms | 66,896 KB | Yes (JVM GC) | 286.0 ms |
| `Node.js (V8)` | 70.15 ms | 47,460 KB | Yes (V8 GC) | — |
| `Python 3` | 132.24 ms | 9,988 KB | Yes (Refcount+GC) | — |

> `punk` uses **58.7× less RAM than Java** and **41.6× less RAM than Node.js** under allocation stress, with **zero GC pauses**. C/C++/Rust are ~6 ms faster on this raw allocation loop because they auto-vectorize the fill/sum loop with AVX2 SIMD and omit runtime bounds checks.

---

### Category 4 — Cold Start (CLI / Serverless), Compile Time & Binary Size (`"ok"`)

| Language | Cold Start | Peak RSS | Compile Time | Binary Size | Dynamic Libs (`ldd`) |
|---|---:|---:|---:|---:|---|
| **`punk`** 🏆 | **0.19 ms** | **1,136 KB** | **1.3 ms** | **1,200 B** | **0 (Static, 0 `libc`)** |
| `C++ (g++ -O3)` | 0.52 ms | 1,268 KB | 32.9 ms | 15,952 B | `libc`, `ld-linux` |
| `C (gcc -O3)` | 0.55 ms | 1,380 KB | 22.2 ms | 15,952 B | `libc`, `ld-linux` |
| `C (clang -O3)` | 0.57 ms | 1,136 KB | 46.0 ms | 15,992 B | `libc`, `ld-linux` |
| `Rust (rustc -O3)` | 0.69 ms | 1,864 KB | 57.6 ms | 4,505,288 B | `libc`, `libgcc_s` |
| `Python 3` | 14.04 ms | 9,168 KB | — | — | Interpreter |
| `Java (OpenJDK)` | 21.99 ms | 43,796 KB | 265.9 ms | 400 B + JVM | JVM |
| `Node.js (V8)` | 50.12 ms | 42,068 KB | — | — | V8 Runtime |

---

### Real-World Application Binary Sizes

| Application | Binary Size | Dynamic Libs (`ldd`) |
|---|---|---|
| `hello.pnk` | **1.2 KB** | `not a dynamic executable` (0) |
| `breakout.pnk` (60fps X11 game) | **9.8 KB** | `not a dynamic executable` (0) |
| `doom.pnk` (60fps 3D raycaster) | **34.4 KB** | `not a dynamic executable` (0) |
| `punkOS` (`BOOTX64.EFI` UEFI OS) | **61 KB** | Bare-metal PE32+ (0) |
| `punkWeb 1.0` (TLS 1.3 + DOM + CSS + Flex + SVG + PNG + JPEG + JS) | **444 KB** | `not a dynamic executable` (0) |

### Differential Verification Against `gcc -O3`

`./verify.sh` runs an automated differential test comparing identical numerical workloads compiled by `punk` vs `gcc -O3`, verifying exact mathematical equality (`80148 == 80148`) and native execution speed.

---

## Performance Best Practices

1. **Use Structure-of-Arrays (SoA)** for large datasets (DOM trees, game entities, pixel buffers) to maximize L1/L2 cache hit rates.
2. **Pre-allocate large buffers once** (`let mut fb = vec_filled(3686400, 0)`) and reuse them across frames instead of allocating per frame.
3. **Reuse scratch vectors** with `vec_clear(&mut tmp)` inside hot loops.
4. **Block on I/O** (`sys_read_byte(fd)`) in event loops instead of busy-polling — achieves **0.0% CPU** at idle.

---

## Current Alpha Syntax Rules (Good to Know)

`punk` is currently in **0.5.0 Alpha**. Keeping these four compiler rules in mind will save you time:

1. **`if` is a statement, not an expression:**
   ```punk
   // Do this:
   let mut color = 0
   if dark == 1 { color = 1 } else { color = 2 }
   ```
2. **Use `while` for non-zero starts or expression bounds:**
   `for i in 0..n` expects a literal `0` start and a simple variable/literal `n`. For `start..end` or `0..(a + b)`, use `while`:
   ```punk
   let mut i = start
   while i < a + b {
       // ...
       i += 1
   }
   ```
3. **`vec_filled(n, val)` is for `let` declarations:**
   To reset an existing vector, use `vec_clear(&mut v)` and push new values.
4. **Array element updates use explicit assignment:**
   Write `arr[i] = arr[i] + 1` rather than `arr[i] += 1`.

---

## Next Steps

Continue to [Chapter 9: The punk Ecosystem](09-ecosystem.md).

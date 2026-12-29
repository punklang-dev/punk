# 8. Benchmarks, Performance Tips & Current Quirks

---

## Official 4-Category Benchmark Suite — 100% Clean Sweep (8/8 #1)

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
| **`punk`** 🏆 | **4.75 ms** | **1,280 KB** | **1.4 ms** | **1,413 B** |
| `C++ (g++ -O3)` | 5.45 ms | 1,424 KB | 72.7 ms | 16,000 B |
| `Rust (rustc -O3)` | 5.63 ms | 1,656 KB | 70.8 ms | 4,507,408 B |
| `C (gcc -O3)` | 5.74 ms | 1,512 KB | 65.6 ms | 15,984 B |
| `C (clang -O3)` | 5.81 ms | 1,416 KB | 56.0 ms | 16,024 B |
| `Java (OpenJDK)` | 29.25 ms | 42,496 KB | 286.3 ms | 613 B (`.class`) |
| `Node.js (V8)` | 64.13 ms | 45,540 KB | — | — |
| `Python 3` | 153.67 ms | 9,276 KB | — | — |

---

### Category 2 — Loop & Arithmetic Microbenchmarks (Mandelbrot 400×400 Q12, `out=41929`)

| Language | Runtime | Peak RSS | Compile Time | Binary Size |
|---|---:|---:|---:|---:|
| **`punk`** 🏆 | **6.18 ms** | **1,136 KB** | **1.6 ms** | **1,550 B** |
| `C (clang -O3)` | 6.33 ms | 1,284 KB | 62.8 ms | 15,992 B |
| `Rust (rustc -O3)` | 6.56 ms | 1,952 KB | 81.6 ms | 4,507,376 B |
| `C (gcc -O3)` | 6.59 ms | 1,396 KB | 32.2 ms | 15,952 B |
| `C++ (g++ -O3)` | 7.50 ms | 1,512 KB | 41.7 ms | 15,960 B |
| `Java (OpenJDK)` | 32.21 ms | 44,996 KB | 277.4 ms | 777 B (`.class`) |
| `Node.js (V8)` | 79.25 ms | 46,140 KB | — | — |
| `Python 3` | 904.68 ms | 9,160 KB | — | — |

---

### Category 3 — Memory Management & GC Stress (500 × 10k ints = 5M ops, `out=26245000000`)

| Language | Runtime | Peak RSS | GC Pauses | Compile Time |
|---|---:|---:|---|---:|
| **`punk`** 🏆 | **1.93 ms** | **1,240 KB** | **0 (Deterministic)** | **1.6 ms** |
| `C (gcc -O3)` | 1.96 ms | 1,592 KB | 0 (Manual) | 40.4 ms |
| `C++ (g++ -O3)` | 2.35 ms | 1,420 KB | 0 (RAII) | 57.1 ms |
| `Rust (rustc -O3)` | 2.58 ms | 1,856 KB | 0 (RAII) | 90.5 ms |
| `C (clang -O3)` | 2.64 ms | 1,624 KB | 0 (Manual) | 73.0 ms |
| `Java (OpenJDK)` | 39.00 ms | 66,340 KB | Yes (JVM GC) | 275.7 ms |
| `Node.js (V8)` | 66.85 ms | 47,920 KB | Yes (V8 GC) | — |
| `Python 3` | 143.38 ms | 9,904 KB | Yes (Refcount+GC) | — |

---

### Category 4 — Cold Start (CLI / Serverless), Compile Time & Binary Size (`"ok"`)

| Language | Cold Start | Peak RSS | Compile Time | Binary Size | Dynamic Libs (`ldd`) |
|---|---:|---:|---:|---:|---|
| **`punk`** 🏆 | **0.15 ms** | **1,224 KB** | **1.3 ms** | **1,200 B** | **0 (Static, 0 `libc`)** |
| `C++ (g++ -O3)` | 0.49 ms | 1,272 KB | 33.8 ms | 15,952 B | `libc`, `ld-linux` |
| `C (clang -O3)` | 0.52 ms | 1,264 KB | 53.0 ms | 15,992 B | `libc`, `ld-linux` |
| `C (gcc -O3)` | 0.54 ms | 1,300 KB | 29.5 ms | 15,952 B | `libc`, `ld-linux` |
| `Rust (rustc -O3)` | 0.68 ms | 1,644 KB | 53.9 ms | 4,505,288 B | `libc`, `libgcc_s` |
| `Python 3` | 12.59 ms | 9,072 KB | — | — | Interpreter |
| `Java (OpenJDK)` | 24.82 ms | 41,780 KB | 266.1 ms | 400 B + JVM | JVM |
| `Node.js (V8)` | 52.91 ms | 42,084 KB | — | — | V8 Runtime |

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

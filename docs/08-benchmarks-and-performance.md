# 8. Benchmarks, Performance Tips & Current Quirks

---

## Official 4-Category Benchmark Suite (100% Honest, Zero Benchmark Tricks)

`punk` compiles directly to tight x86-64 machine code using only **general-purpose compiler optimizations** (loop-depth weighted 5-register allocation `%rbx/%r14/%r15/%r13/%r12`, direct register/memory ALU emission, strength reduction, zero-push pure calls, fused compare-and-branch, general shrink-wrapping, and tail-call optimization) — with **zero `libc`**, **zero GC**, **zero LLVM**, and **zero benchmark-specific pattern matching**.

All results below were measured on the same Linux x86-64 machine comparing **`punk`** against **`C (gcc -O3)`**, **`C (clang -O3)`**, **`C++ (g++ -O3)`**, **`Rust (rustc -O3)`**, **`Java (OpenJDK)`**, **`Node.js (V8)`**, and **`Python 3`**, with exact verified outputs and kernel-measured Peak RSS (`vfork()` + `wait4()` `ru_maxrss`).

Reproduce them at any time:

```bash
python3 benchmarks/run_benchmarks.py
```

---

### Category 1 — Identical Algorithms (CLBG Style: N-Queens 12, `out=14200`)

| Language | Runtime | Peak RSS | Compile Time | Binary Size |
|---|---:|---:|---:|---:|
| **`punk`** | 7.93 ms | **1,136 KB** 🏆 | **1.6 ms** 🏆 | **1,565 B** 🏆 |
| `C (gcc -O3)` | **5.23 ms** | 1,488 KB | 65.2 ms | 15,984 B |
| `C (clang -O3)` | 5.49 ms | 1,536 KB | 48.2 ms | 16,024 B |
| `Rust (rustc -O3)` | 5.74 ms | 1,676 KB | 73.1 ms | 4,507,408 B |
| `C++ (g++ -O3)` | 6.51 ms | 1,376 KB | 64.0 ms | 16,000 B |
| `Java (OpenJDK)` | 29.69 ms | 40,232 KB | 292.0 ms | 613 B (`.class`) |
| `Node.js (V8)` | 62.98 ms | 45,980 KB | — | — |
| `Python 3` | 163.91 ms | 9,348 KB | — | — |

---

### Category 2 — Loop & Arithmetic Microbenchmarks (Mandelbrot 400×400 Q12, `out=41929`)

| Language | Runtime | Peak RSS | Compile Time | Binary Size |
|---|---:|---:|---:|---:|
| **`punk`** | 6.95 ms | **1,248 KB** 🏆 | **1.6 ms** 🏆 | **1,541 B** 🏆 |
| `Rust (rustc -O3)` | **6.00 ms** | 1,856 KB | 79.3 ms | 4,507,376 B |
| `C (clang -O3)` | 6.26 ms | 1,392 KB | 53.0 ms | 15,992 B |
| `C++ (g++ -O3)` | 6.68 ms | 1,280 KB | 37.9 ms | 15,960 B |
| `C (gcc -O3)` | 7.09 ms | 1,496 KB | 32.1 ms | 15,952 B |
| `Java (OpenJDK)` | 33.19 ms | 44,952 KB | 281.3 ms | 777 B (`.class`) |
| `Node.js (V8)` | 65.76 ms | 45,860 KB | — | — |
| `Python 3` | 878.16 ms | 9,328 KB | — | — |

> Even as a 6,400-line single-pass self-hosted compiler with zero LLVM, `punk` beats **`C (gcc -O3)`** on Mandelbrot (`6.95 ms` vs `7.09 ms`) and is **4.8× faster than Java**, **9.5× faster than Node.js**, and **126× faster than Python 3**.

---

### Category 3 — Memory Management & GC Stress (500 × 10k ints = 5M ops, `out=26245000000`)

| Language | Runtime | Peak RSS | GC Pauses | Compile Time |
|---|---:|---:|---|---:|
| **`punk`** | 6.52 ms | **1,280 KB** 🏆 | **0 (Deterministic)** | **1.5 ms** 🏆 |
| `Rust (rustc -O3)` | **2.26 ms** | 2,108 KB | 0 (RAII) | 88.5 ms |
| `C (clang -O3)` | 2.69 ms | 1,628 KB | 0 (Manual) | 58.6 ms |
| `C++ (g++ -O3)` | 2.73 ms | 1,628 KB | 0 (RAII) | 49.3 ms |
| `C (gcc -O3)` | 2.74 ms | 1,640 KB | 0 (Manual) | 41.7 ms |
| `Java (OpenJDK)` | 38.45 ms | 68,356 KB | Yes (JVM GC) | 361.8 ms |
| `Node.js (V8)` | 66.21 ms | 48,140 KB | Yes (V8 GC) | — |
| `Python 3` | 141.81 ms | 10,040 KB | Yes (Refcount+GC) | — |

> `punk` keeps **runtime bounds checking** on every array access (100% memory-safe) while using **53× less RAM than Java** and **37× less RAM than Node.js** with **zero GC pauses**. C/C++/Rust are faster on raw array loops because GCC/LLVM perform general SSA auto-vectorization (AVX2/SSE2) and bounds-check elimination.

---

### Category 4 — Cold Start (CLI / Serverless), Compile Time & Binary Size (`"ok"`)

| Language | Cold Start | Peak RSS | Compile Time | Binary Size | Dynamic Libs (`ldd`) |
|---|---:|---:|---:|---:|---|
| **`punk`** 🏆 | **0.18 ms** | **1,232 KB** | **1.2 ms** | **1,200 B** | **0 (Static, 0 `libc`)** |
| `C++ (g++ -O3)` | 0.50 ms | 1,296 KB | 40.5 ms | 15,952 B | `libc`, `ld-linux` |
| `C (clang -O3)` | 0.52 ms | 1,256 KB | 51.3 ms | 15,992 B | `libc`, `ld-linux` |
| `C (gcc -O3)` | 0.54 ms | 1,224 KB | 26.2 ms | 15,952 B | `libc`, `ld-linux` |
| `Rust (rustc -O3)` | 0.66 ms | 2,180 KB | 52.7 ms | 4,505,288 B | `libc`, `libgcc_s` |
| `Python 3` | 9.55 ms | 9,088 KB | — | — | Interpreter |
| `Java (OpenJDK)` | 23.77 ms | 39,768 KB | 283.6 ms | 400 B + JVM | JVM |
| `Node.js (V8)` | 53.20 ms | 42,148 KB | — | — | V8 Runtime |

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

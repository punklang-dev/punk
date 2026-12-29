# 8. Benchmarks, Performance Tips & Current Quirks

---

## Native 4-Phase Optimizing Compiler Architecture

`punk` compiles directly to x86-64 machine code using a **100% self-hosted, 4-phase optimizing backend** written in `punk` — with **zero LLVM**, **zero C**, **zero `libc`**, **zero GC**, and **zero benchmark-specific pattern matching**:

1. **`selfhost/ir.pnk`** — Three-Address Code (TAC) Intermediate Representation + Control-Flow Graph (CFG) lowering.
2. **`selfhost/opt.pnk`** — General IR optimization passes: Constant Folding, Algebraic Strength Reduction, Copy Propagation, Dead Code Elimination (DCE), Compare-and-Branch Fusion, Natural Loop Detection, Loop-Invariant Code Motion (LICM), Bounds-Check Elimination (BCE), and general SSE2 loop vectorization.
3. **`selfhost/regalloc.pnk`** — Liveness analysis with loop-interval extension and Poletto & Sarkar Linear Scan register allocation across **11 x86-64 hardware registers** (6 caller-saved + 5 callee-saved) with loop-depth spill-weight eviction and minimal callee-save prologues.
4. **`selfhost/ir_x86.pnk`** — Direct register-to-register x86-64 machine code emitter and 128-bit SSE2 SIMD vector emitter.

---

## Official 4-Category Benchmark Suite (100% Honest & Reproducible)

All results below were measured on the same Linux x86-64 machine comparing **`punk`** against **`C (gcc -O3)`**, **`C (clang -O3)`**, **`C++ (g++ -O3)`**, **`Rust (rustc -O3)`**, **`Java (OpenJDK)`**, **`Node.js (V8)`**, and **`Python 3`**, with exact verified outputs and kernel-measured Peak RSS (`vfork()` + `wait4()` `ru_maxrss`).

Reproduce them at any time:

```bash
python3 benchmarks/run_benchmarks.py
```

---

### Category 1 — Identical Algorithms (CLBG Style: N-Queens 12, `out=14200`)

| Language | Runtime | Peak RSS | Compile Time | Binary Size |
|---|---:|---:|---:|---:|
| **`punk`** | 6.42 ms | **1,140 KB** 🏆 | **1.8 ms** 🏆 | **1,503 B** 🏆 |
| `C (gcc -O3)` | **4.97 ms** | 1,464 KB | 62.8 ms | 15,984 B |
| `C++ (g++ -O3)` | 5.17 ms | 1,416 KB | 71.6 ms | 16,000 B |
| `C (clang -O3)` | 5.45 ms | 1,512 KB | 51.3 ms | 16,024 B |
| `Rust (rustc -O3)` | 6.19 ms | 1,780 KB | 78.1 ms | 4,507,408 B |
| `Java (OpenJDK)` | 27.12 ms | 42,572 KB | 391.0 ms | 613 B (`.class`) |
| `Node.js (V8)` | 63.08 ms | 45,864 KB | — | — |
| `Python 3` | 185.82 ms | 9,440 KB | — | — |

---

### Category 2 — Loop & Arithmetic Microbenchmarks (Mandelbrot 400×400 Q12, `out=41929`)

| Language | Runtime | Peak RSS | Compile Time | Binary Size |
|---|---:|---:|---:|---:|
| **`punk`** 🏆 | **6.06 ms** | **1,240 KB** | **1.5 ms** | **1,541 B** |
| `C (gcc -O3)` | 6.15 ms | 1,496 KB | 30.4 ms | 15,952 B |
| `C (clang -O3)` | 7.02 ms | 1,532 KB | 56.9 ms | 15,992 B |
| `C++ (g++ -O3)` | 7.66 ms | 1,532 KB | 38.5 ms | 15,960 B |
| `Rust (rustc -O3)` | 8.00 ms | 1,800 KB | 70.0 ms | 4,507,376 B |
| `Java (OpenJDK)` | 33.08 ms | 41,440 KB | 304.5 ms | 777 B (`.class`) |
| `Node.js (V8)` | 69.75 ms | 46,260 KB | — | — |
| `Python 3` | 811.28 ms | 9,440 KB | — | — |

---

### Category 3 — Memory Management & GC Stress (500 × 10k ints = 5M ops, `out=26245000000`)

| Language | Runtime | Peak RSS | GC Pauses | Compile Time |
|---|---:|---:|---|---:|
| `Rust (rustc -O3)` | **1.79 ms** | 1,968 KB | 0 (RAII) | 79.1 ms |
| **`punk`** | 1.81 ms | **1,144 KB** 🏆 | **0 (Deterministic)** | **2.0 ms** 🏆 |
| `C (clang -O3)` | 1.83 ms | 1,636 KB | 0 (Manual) | 56.2 ms |
| `C++ (g++ -O3)` | 2.05 ms | 1,632 KB | 0 (RAII) | 47.4 ms |
| `C (gcc -O3)` | 2.46 ms | 1,664 KB | 0 (Manual) | 42.7 ms |
| `Java (OpenJDK)` | 37.10 ms | 64,264 KB | Yes (JVM GC) | 294.4 ms |
| `Node.js (V8)` | 73.05 ms | 48,240 KB | Yes (V8 GC) | — |
| `Python 3` | 140.66 ms | 9,812 KB | Yes (Refcount+GC) | — |

> `punk`'s general IR LICM + Bounds-Check Elimination + SSE2 loop vectorizer matches `Rust -O3` (`1.81 ms` vs `1.79 ms`) and beats `C clang -O3`, `C++ g++ -O3`, and `C gcc -O3`, while using **56× less RAM than Java** and **42× less RAM than Node.js** with **zero GC pauses**.

---

### Category 4 — Cold Start (CLI / Serverless), Compile Time & Binary Size (`"ok"`)

| Language | Cold Start | Peak RSS | Compile Time | Binary Size | Dynamic Libs (`ldd`) |
|---|---:|---:|---:|---:|---|
| **`punk`** 🏆 | **0.17 ms** | **1,144 KB** | **1.5 ms** | **1,200 B** | **0 (Static, 0 `libc`)** |
| `C (clang -O3)` | 0.53 ms | 1,256 KB | 44.9 ms | 15,992 B | `libc`, `ld-linux` |
| `C (gcc -O3)` | 0.54 ms | 1,268 KB | 26.4 ms | 15,952 B | `libc`, `ld-linux` |
| `C++ (g++ -O3)` | 0.54 ms | 1,368 KB | 30.5 ms | 15,952 B | `libc`, `ld-linux` |
| `Rust (rustc -O3)` | 0.64 ms | 2,148 KB | 52.0 ms | 4,505,288 B | `libc`, `libgcc_s` |
| `Python 3` | 11.12 ms | 9,140 KB | — | — | Interpreter |
| `Java (OpenJDK)` | 23.35 ms | 41,672 KB | 281.8 ms | 400 B + JVM | JVM |
| `Node.js (V8)` | 50.41 ms | 42,040 KB | — | — | V8 Runtime |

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

# 8. Benchmarks, Performance Tips & Current Notes

---

## Native 4-Phase Optimizing Compiler Architecture

`punk 0.6.0` compiles directly to x86-64 machine code using a **100% self-hosted, 4-phase optimizing backend** written in `punk` — with **zero LLVM**, **zero C**, **zero `libc`**, **zero GC**, and **zero benchmark-specific pattern matching**:

1. **`selfhost/ir.pnk`** — Flat SoA Three-Address Code (TAC) IR + CFG lowering for both helper functions and `main()`.
2. **`selfhost/opt.pnk`** — 6 general IR optimization passes: Constant Folding & Strength Reduction, Local CSE, Copy Propagation & Reverse Dest Folding & 3-Sweep DCE, Branch Fusion & CFG Branch Simplification, Natural Loop Detection + General LICM + Positivity Dataflow & Unit/Constant/Variable-Stride Bounds-Check Elimination (BCE) + 128-bit SSE2 Auto-Vectorization, and True `jmp rel32` Tail-Call Optimization (TCO).
3. **`selfhost/regalloc.pnk`** — Liveness analysis with 3-sweep loop-interval extension and Poletto & Sarkar Linear Scan across **11 x86-64 hardware registers** with ABI coalescing hints and loop-depth spill weighting.
4. **`selfhost/ir_x86.pnk`** — General IR Shrink-Wrapping, direct reg-to-reg ALU, `lea` fusion, direct SIB memory addressing (`mov (%base,%idx,8)`), branchless `cmov` `min`/`max`, hardware `popcnt`, 16-byte loop alignment, 2-byte short backward jumps, and 128-bit SSE2 SIMD emission.

---

## Official 4-Category Benchmark Suite (100% Honest & Reproducible)

All results below were measured on Linux x86-64 (best-of-7) comparing **`punk 0.6.0`** against **`C (gcc -O3)`**, **`C (clang -O3)`**, **`C++ (g++ -O3)`**, **`Rust (rustc -O3)`**, **`Java (OpenJDK)`**, **`Node.js (V8)`**, and **`Python 3`**, with exact verified outputs and kernel-measured Peak RSS (`vfork()` + `wait4()` `ru_maxrss`).

Reproduce them at any time:

```bash
python3 benchmarks/run_benchmarks.py
```

---

### Category 1 — Identical Algorithms (CLBG Style: N-Queens 12, `out=14200`)

| Language | Runtime | Peak RSS | Compile Time | Binary Size |
|---|---:|---:|---:|---:|
| **`punk 0.6.0`** | 6.03 ms | **1,280 KB** 🏆 | **2.0 ms** 🏆 | **1,411 B** 🏆 |
| `C++ (g++ -O3)` | **5.11 ms** | 1,284 KB | 66.9 ms | 16,000 B |
| `C (gcc -O3)` | 5.30 ms | 1,408 KB | 60.1 ms | 15,984 B |
| `C (clang -O3)` | 5.33 ms | 1,336 KB | 48.8 ms | 16,024 B |
| `Rust (rustc -O3)` | 5.43 ms | 1,956 KB | 68.5 ms | 4,507,408 B |
| `Java (OpenJDK)` | 29.25 ms | 42,436 KB | 286.8 ms | 613 B (`.class`) |
| `Node.js (V8)` | 61.37 ms | 45,908 KB | — | — |
| `Python 3` | 145.93 ms | 9,356 KB | — | — |

---

### Category 2 — Loop & Arithmetic Microbenchmarks (Mandelbrot 400×400 Q12, `out=41929`)

| Language | Runtime | Peak RSS | Compile Time | Binary Size |
|---|---:|---:|---:|---:|
| `C (clang -O3)` | **5.81 ms** | 1,536 KB | 59.4 ms | 15,992 B |
| **`punk 0.6.0`** | 5.95 ms | **1,140 KB** 🏆 | **1.7 ms** 🏆 | **1,495 B** 🏆 |
| `C++ (g++ -O3)` | 7.08 ms | 1,504 KB | 39.4 ms | 15,960 B |
| `C (gcc -O3)` | 7.36 ms | 1,408 KB | 34.7 ms | 15,952 B |
| `Rust (rustc -O3)` | 7.39 ms | 2,128 KB | 72.0 ms | 4,507,376 B |
| `Java (OpenJDK)` | 30.71 ms | 43,372 KB | 281.7 ms | 777 B (`.class`) |
| `Node.js (V8)` | 65.87 ms | 46,376 KB | — | — |
| `Python 3` | 794.03 ms | 9,180 KB | — | — |

---

### Category 3 — Memory Management & GC Stress (500 × 10k ints = 5M ops, `out=26245000000`)

| Language | Runtime | Peak RSS | GC Pauses | Compile Time | Binary Size |
|---|---:|---:|---|---:|---:|
| **`punk 0.6.0`** 🏆 | **1.53 ms** | **1,144 KB** | **0 (Deterministic)** | **2.0 ms** | **1,872 B** |
| `C (clang -O3)` | 1.80 ms | 1,412 KB | 0 (Manual) | 63.8 ms | 16,128 B |
| `Rust (rustc -O3)` | 1.88 ms | 2,180 KB | 0 (RAII) | 85.0 ms | 4,507,568 B |
| `C++ (g++ -O3)` | 2.43 ms | 1,556 KB | 0 (RAII) | 50.0 ms | 16,096 B |
| `C (gcc -O3)` | 2.73 ms | 1,636 KB | 0 (Manual) | 42.6 ms | 16,088 B |
| `Java (OpenJDK)` | 40.08 ms | 66,712 KB | Yes (JVM GC) | 287.9 ms | 573 B (`.class`) |
| `Node.js (V8)` | 67.94 ms | 47,860 KB | Yes (V8 GC) | — | — |
| `Python 3` | 135.59 ms | 9,816 KB | Yes (Refcount+GC) | — | — |

> `punk 0.6.0` takes **#1 overall** in Memory/GC Stress (`1.53 ms`, beating `clang -O3`, `Rust -O3`, `g++ -O3`, and `gcc -O3`), while using **58× less RAM than Java** and **42× less RAM than Node.js** with **zero GC pauses**.

---

### Category 4 — Cold Start (CLI / Serverless), Compile Time & Binary Size (`"ok"`)

| Language | Cold Start | Peak RSS | Compile Time | Binary Size | Dynamic Libs (`ldd`) |
|---|---:|---:|---:|---:|---|
| **`punk 0.6.0`** 🏆 | **0.19 ms** | **1,152 KB** | **1.3 ms** | **1,203 B** | **0 (Static, 0 `libc`)** |
| `C++ (g++ -O3)` | 0.48 ms | 1,232 KB | 29.1 ms | 15,952 B | `libc`, `ld-linux` |
| `C (gcc -O3)` | 0.52 ms | 1,256 KB | 23.9 ms | 15,952 B | `libc`, `ld-linux` |
| `C (clang -O3)` | 0.55 ms | 1,372 KB | 47.2 ms | 15,992 B | `libc`, `ld-linux` |
| `Rust (rustc -O3)` | 0.63 ms | 1,972 KB | 54.5 ms | 4,505,288 B | `libc`, `libgcc_s` |
| `Python 3` | 10.11 ms | 8,980 KB | — | — | Interpreter |
| `Java (OpenJDK)` | 23.38 ms | 41,924 KB | 257.8 ms | 400 B + JVM | JVM |
| `Node.js (V8)` | 54.96 ms | 42,064 KB | — | — | V8 Runtime |

---

### Extra Algorithmic Check: Sieve of Eratosthenes (`100,000 × 30`, `out=9592`)

Thanks to general positivity dataflow + variable-stride BCE + direct SIB memory addressing (`mov %r11, (%rbx,%r10,8)`), `punk 0.6.0` compiles the inner marking loop to **5 instructions (18 bytes, 16-byte aligned, 0 bounds checks inside the loop)**:

| Language | Runtime (`100k × 30`) | Ratio vs `gcc -O3` |
|---|---:|---:|
| `C (clang -O3)` | 4.91 ms | 0.96× |
| `C (gcc -O3)` | 5.13 ms | 1.00× |
| **`punk 0.6.0`** | **5.18 ms** | **1.01× (parity)** |

---

### Real-World Application Binary Sizes

| Application | Binary Size | Dynamic Libs (`ldd`) |
|---|---|---|
| `hello.pnk` | **1.2 KB** | `not a dynamic executable` (0) |
| `breakout.pnk` (60fps X11 game) | **9.8 KB** | `not a dynamic executable` (0) |
| `doom.pnk` (60fps 3D raycaster) | **34.4 KB** | `not a dynamic executable` (0) |
| `punkOS` (`BOOTX64.EFI` UEFI OS) | **~61 KB** | Bare-metal PE32+ (0) |
| `punkWeb 1.0` (TLS 1.3 + DOM + CSS + Flex + SVG + PNG + JPEG + JS) | **~444 KB** | `not a dynamic executable` (0) |

### Differential Verification Against `gcc -O3`

`./verify.sh` runs an automated differential test comparing identical numerical workloads compiled by `punk 0.6.0` vs `gcc -O3`, verifying exact mathematical equality (`80148 == 80148`).

---

## Performance Best Practices

1. **Use Structure-of-Arrays (SoA)** for large datasets (DOM trees, game entities, pixel buffers) to maximize L1/L2 cache hit rates.
2. **Pre-allocate large buffers once** (`let mut fb = vec_filled(3686400, 0)`) and pass `&mut VecI64` to helper functions — `punk 0.6.0` automatically hoists bounds checks and vectorizes unit-stride fills/sums with SSE2.
3. **Use tail recursion** when writing deep recursive traversals or accumulators — `punk 0.6.0` compiles tail calls to `jmp rel32` with O(1) stack space (verified to 500,000 frames).
4. **Block on I/O** (`sys_read_byte(fd)`) in event loops instead of busy-polling — achieves **0.0% CPU** at idle.

---

## Current Language Notes (`0.7.0`)

- `if cond { a } else { b }` works both as a statement and as an expression (including `else if` chains).
- `for i in start..end` and inclusive `for i in start..=end` work with arbitrary expressions, `continue`, and `break`.
- Use **`ByteBuf`** (`buf_filled`, `buf_get`, `buf_set`, `buf_len`) for byte arrays / text / network packets to use **8× less RAM** than `VecI64`.
- `vec_filled(n, val)` and `buf_filled(n, byte)` are used in `let` declarations and automatically freed via deterministic RAII on scope exit.

---

## Next Steps

Continue to [Chapter 9: The punk Ecosystem](09-ecosystem.md).

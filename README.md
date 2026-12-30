<div align="center">

<img src="assets/punk-logo.svg" alt="punk logo" width="155" height="155" />

# punk

**No C. No Rust. No LLVM. No `as`. No `ld`. No `libc`. No Garbage Collector.**  
**A 100% self-hosted, 4-phase optimizing x86-64 programming language built from scratch — Python-like clarity, C/Rust machine-code speed.**

[![Version](https://img.shields.io/badge/version-0.6.0-111111?style=flat-square)](docs/ROADMAP.md)
[![Self-Hosted](https://img.shields.io/badge/self--hosted-100%25%20fixed%20point-00c853?style=flat-square)](#-self-hosting-fixed-point--verification)
[![Zero Deps](https://img.shields.io/badge/deps-0%20LLVM%20%7C%200%20libc%20%7C%200%20GC-ff5252?style=flat-square)](#why-punk)
[![License](https://img.shields.io/badge/license-MIT%20%2F%20Apache--2.0-2979ff?style=flat-square)](#-license)

[Quick Start](#-quick-start) · [Documentation](docs/README.md) · [Compiler Pipeline](#-how-punk-060-works) · [Benchmarks](#-benchmarks-100-honest--reproducible) · [Ecosystem](#-the-punk-ecosystem) · [Español](README.es.md)

</div>

---

## Why `punk`?

Modern toolchains pull gigabytes of compilers, LLVM passes, linkers, and runtimes just to print `"Hello, world!"`. **`punk` strips everything down to bare silicon — without sacrificing real compiler optimization**:

- **100% Self-Hosted 4-Phase Optimizing Compiler**: Written in `punk` ([`selfhost/punkc_boot.pnk`](selfhost/punkc_boot.pnk), [`ir.pnk`](selfhost/ir.pnk), [`opt.pnk`](selfhost/opt.pnk), [`regalloc.pnk`](selfhost/regalloc.pnk), [`ir_x86.pnk`](selfhost/ir_x86.pnk)), compiling itself to a byte-for-byte **3-stage fixed point** (`stage2 == stage3`).
- **Textbook General Optimizations — Zero Benchmark Tricks**:
  - Three-Address Code (TAC) IR + Control-Flow Graph (CFG) lowering
  - Constant Folding, Algebraic Strength Reduction, Local CSE, Copy Propagation, Reverse Dest Folding, 3-Sweep DCE
  - Branch Fusion (`JCC`/`JCC_IMM`), CFG Branch Simplification, **True `jmp rel32` Tail-Call Optimization** (verified at **500,000-deep** recursion with O(1) stack!)
  - Natural Loop Detection, General LICM, Positivity Dataflow + **Unit/Constant/Variable-Stride Bounds-Check Elimination (BCE)**, and **128-bit SSE2 Auto-Vectorization**
  - **Poletto & Sarkar Linear Scan Register Allocator** across **11 x86-64 hardware registers** with loop-depth spill weighting & ABI coalescing hints
  - **General IR Shrink-Wrapping**, direct SIB memory addressing (`mov (%base,%idx,8)`), `lea` fusion, 16-byte loop alignment, and 2-byte short backward jumps
- **Zero Runtime Overhead**: No `libc`, no dynamic linker (`ldd` → *not a dynamic executable*), no Garbage Collector pauses. Emits standalone **ELF64** (Linux) and **PE32+** (UEFI `BOOTX64.EFI`) binaries directly.
- **Instant Compilation**: Compiles & runs programs in **~1.3–2.0 ms** — **20×–45× faster** than `gcc`, `clang`, and `rustc`.
- **Proven on Real Systems**: Powers a **3D raycasting DOOM engine** (34 KB), a **bootable UEFI graphical OS** ([`punkOS`](https://github.com/punklang-dev/punkOS)), and a **native TLS 1.3 + DOM + CSS + Flexbox + SVG + JS web browser** ([`punkWeb`](https://github.com/punklang-dev/punkWeb)).

---

## ⚡ Quick Start

```bash
git clone https://github.com/punklang-dev/punk.git
cd punk
./punk --version   # punk 0.6.0 (100% self-hosted 4-phase optimizing x86-64 compiler, 0 LLVM, 0 libc, 0 GC)
```

Write clean, zero-boilerplate `.pnk` code:

```punk
// hello.pnk
fn tail_sum(n: i64, acc: i64) -> i64 {
    if n <= 0 { return acc }
    return tail_sum(n - 1, acc + n) // Compiled as true jmp rel32 TCO (O(1) stack!)
}

fn main() {
    let mut grid = vec_filled(5, 10)
    for i in 0..5 {
        if i == 2 { continue }
        grid[i] += i * 3
    }
    println("500k tail sum = {}", tail_sum(500000, 0))
    println("grid[4]       = {}", grid[4])
}
```

Compile, check, and run natively:

```bash
./punk check hello.pnk          # fast syntax, type & borrow check (0 codegen)
./punk hello.pnk                # compile & run in ~1.5 ms
./punkc hello.pnk my_app        # emit standalone ~1.3 KB static ELF64 binary
./my_app && ldd my_app          # -> "not a dynamic executable"
```

---

## 🏁 Benchmarks (100% Honest & Reproducible)

Measured on Linux x86-64 (best-of-7, kernel `vfork()`+`wait4()` Peak RSS, exact verified outputs) across all **4 industry benchmark categories** — zero benchmark-specific tricks. Reproduce anytime with `python3 benchmarks/run_benchmarks.py`:

| Benchmark | **`punk 0.6.0`** | `C gcc -O3` | `C clang -O3` | `C++ g++ -O3` | `Rust -O3` | `Java` | `Node.js` | `Python 3` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **1. N-Queens(12)** *(CLBG)* | 6.03 ms | 5.30 ms | 5.33 ms | **5.11 ms** | 5.43 ms | 29.25 ms | 61.37 ms | 145.93 ms |
| **2. Mandelbrot 400×400** *(Arith)* | 5.95 ms | 7.36 ms | **5.81 ms** | 7.08 ms | 7.39 ms | 30.71 ms | 65.87 ms | 794.03 ms |
| **3. MemStress 5M ops** *(Mem/GC)* | **1.53 ms** 🏆 | 2.73 ms | 1.80 ms | 2.43 ms | 1.88 ms | 40.08 ms | 67.94 ms | 135.59 ms |
| **4. Cold Start** *(CLI/Serverless)* | **0.19 ms** 🏆 | 0.52 ms | 0.55 ms | 0.48 ms | 0.63 ms | 23.38 ms | 54.96 ms | 10.11 ms |
| **Total (All 4 Categories)** | **13.70 ms** | 15.91 ms | **13.49 ms** | 15.10 ms | 15.33 ms | 123.42 ms | 250.14 ms | 1,085.66 ms |
| **Peak RSS (Cat 3 / Cat 4)** | **1.1 MB** 🏆 | 1.6 MB | 1.4 MB | 1.5 MB | 2.1 MB | 66.7 MB | 47.9 MB | 9.8 MB |
| **Compile Time** | **1.3–2.0 ms** 🏆 | 24–60 ms | 47–64 ms | 29–67 ms | 55–85 ms | 258–288 ms | — | — |
| **Binary Size (Cat 4)** | **1,203 B** 🏆 | 15,952 B | 15,992 B | 15,952 B | 4.5 MB | JVM | V8 | CPython |

Plus **Sieve of Eratosthenes (100k × 30, `out=9592`)**: **`punk 0.6.0` = 5.18 ms** vs `gcc -O3` = 5.13 ms (**1.00× parity** via general positivity dataflow + variable-stride BCE + direct SIB `mov (%rbx,%r10,8)`). Full details in [Chapter 8: Benchmarks & Performance](docs/08-benchmarks-and-performance.md).

---

## 🧠 How `punk 0.6.0` Works

```text
  source.pnk (+ imports)
            │
            ▼
  ┌──────────────────────────┐
  │ 1. Lexer + Safety Pass   │  Ownership/borrow checks, arity, types (`./punk check`)
  └────────────┬─────────────┘
               ▼
  ┌──────────────────────────┐
  │ 2. TAC IR + CFG Lowering │  selfhost/ir.pnk (functions & main() -> 3-address IR)
  └────────────┬─────────────┘
               ▼
  ┌──────────────────────────┐
  │ 3. IR Optimizer          │  selfhost/opt.pnk (Fold, CSE, DCE, LICM, BCE, SSE2, TCO)
  └────────────┬─────────────┘
               ▼
  ┌──────────────────────────┐
  │ 4. Linear Scan RegAlloc  │  selfhost/regalloc.pnk (11 HW regs, loop-weighted spills)
  └────────────┬─────────────┘
               ▼
  ┌──────────────────────────┐
  │ 5. x86-64 + ELF64/PE32+  │  selfhost/ir_x86.pnk (Shrink-Wrap, SIB, LEA, 16B align)
  └────────────┬─────────────┘
               │
       ┌───────┴────────┐
       ▼                ▼
  Linux ELF64       UEFI PE32+
  (0 libc,          (BOOTX64.EFI,
   raw syscalls)     bare-metal OS)
```

---

## 📚 Complete Documentation

The documentation is organized into **9 focused chapters** — from your first program to hacking on the 4-phase optimizing compiler:

| Chapter | Topic | Description |
|---|---|---|
| **[Hub](docs/README.md)** | Documentation Index | Full learning path and reference map. |
| **[01](docs/01-getting-started.md)** | Getting Started | CLI commands (`./punk`, `./punk check`, `./punkc`), `punk.toml`, 0-dep ELF64 verification. |
| **[02](docs/02-language-basics.md)** | Language Basics | `let`/`let mut`, `~` bitwise NOT, `arr[i] +=`, `if`/`else`, `while`, `for` + `continue`/`break`. |
| **[03](docs/03-functions-and-modules.md)** | Functions & Modules | Recursion, true TCO, `&VecI64`/`&mut VecI64` borrowing, multi-file `import`. |
| **[04](docs/04-data-structures-and-memory.md)** | Data Structures & Memory | `VecI64`, `bytes(...)`, String Pools, Structure-of-Arrays (SoA), deterministic RAII. |
| **[05](docs/05-systems-and-syscalls.md)** | Systems & Networking | Raw Linux x86-64 syscalls, TCP/UDP sockets, `sys_getrandom`, X11 framebuffers. |
| **[06](docs/06-uefi-and-baremetal.md)** | UEFI & Bare-Metal | Bootable `BOOTX64.EFI`, `port_in8`/`port_out8`, GOP double-buffering, ESP32. |
| **[07](docs/07-compiler-architecture.md)** | Compiler Architecture | Inside the 4-phase native optimizing backend (`ir`, `opt`, `regalloc`, `ir_x86`) & fixed point. |
| **[08](docs/08-benchmarks-and-performance.md)** | Benchmarks & Performance | Complete 4-category benchmarks, Sieve parity, performance tips & current notes. |
| **[09](docs/09-ecosystem.md)** | Ecosystem & Contributing | Overview of all 4 repos and how to contribute. |

Quick references: [Specification (`docs/SPEC.md`)](docs/SPEC.md) · [Cheat Sheet (`docs/GUIDE.md`)](docs/GUIDE.md) · [Roadmap (`docs/ROADMAP.md`)](docs/ROADMAP.md).

---

## 🌐 The `punk` Ecosystem

Each major project lives in its own clean repository under [**`punklang-dev`**](https://github.com/punklang-dev):

| Repository | What it is | Binary Size | Dependencies |
|---|---|---|---|
| [**`punk`**](https://github.com/punklang-dev/punk) | Core language, 4-phase optimizing self-hosted compiler & 9-chapter docs | ~371 KB | **0** |
| [**`punk-examples`**](https://github.com/punklang-dev/punk-examples) | 3D DOOM, Breakout, Quicksort, Dijkstra, TCO/SIMD showcase, HTTP server, X11, ESP32 | 1.2 – 34 KB | **0** |
| [**`punkOS`**](https://github.com/punklang-dev/punkOS) | Bootable UEFI x86-64 graphical OS with 6 native hardware drivers | ~61 KB | **0** |
| [**`punkWeb`**](https://github.com/punklang-dev/punkWeb) | Desktop browser (`punkWeb 2.1`) + 0-`libc` native web engine (`punkWeb 1.0`: TLS 1.3 + DOM + CSS + Flex + SVG/PNG/JPEG + JS) | ~444 KB *(native)* | **0** *(native)* |

---

## 🔁 Self-Hosting Fixed Point & Verification

Run the full verification suite (**20 test suites** including 500k-deep TCO & IR optimizer verifier + `punk check` + differential numerical test against `gcc -O3` + **3-stage bootstrap fixed-point `stage2 == stage3`**):

```bash
./verify.sh
```

---

## 📄 License

Dual-licensed under **MIT** ([LICENSE-MIT](LICENSE-MIT)) or **Apache-2.0** ([LICENSE-APACHE](LICENSE-APACHE)), at your option — following the Rust licensing model.

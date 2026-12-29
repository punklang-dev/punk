<div align="center">

<img src="assets/punk-logo.svg" alt="punk logo" width="155" height="155" />

# punk

**No C. No Rust. No LLVM. No `as`. No `ld`. No `libc`. No Garbage Collector.**  
**A 100% self-hosted x86-64 programming language built from scratch — Python-like clarity, raw machine-code speed.**

[![Version](https://img.shields.io/badge/version-0.5.0%20Alpha-111111?style=flat-square)](docs/ROADMAP.md)
[![Self-Hosted](https://img.shields.io/badge/self--hosted-100%25%20fixed%20point-00c853?style=flat-square)](#-self-hosting-fixed-point)
[![Zero Deps](https://img.shields.io/badge/deps-0%20LLVM%20%7C%200%20libc%20%7C%200%20GC-ff5252?style=flat-square)](#-why-punk)
[![License](https://img.shields.io/badge/license-MIT%20%2F%20Apache--2.0-2979ff?style=flat-square)](#-license)

[Quick Start](#-quick-start) · [Documentation](docs/README.md) · [Architecture](#-how-punk-works) · [Ecosystem](#-the-punk-ecosystem) · [Benchmarks](#-real-world-footprint) · [Español](README.es.md)

</div>

---

## Why `punk`?

Modern toolchains pull gigabytes of compilers, linkers, standard libraries, and runtime VMs just to print `"Hello, world!"`. **`punk` strips everything down to bare silicon**:

- **100% Self-Hosted**: The compiler ([`selfhost/punkc_boot.pnk`](selfhost/punkc_boot.pnk)) is written in `punk` and compiles itself to a byte-for-byte **3-stage fixed point** (`stage2 == stage3`).
- **Direct Machine-Code Emission**: Translates `.pnk` source straight into **x86-64 opcodes** and emits **ELF64** (Linux) or **PE32+** (UEFI `BOOTX64.EFI`) binaries directly — zero LLVM, zero `gcc`, zero `as`, zero `ld`.
- **Zero Runtime Overhead**: No `libc`, no dynamic linker (`ldd` → *not a dynamic executable*), no Garbage Collector pauses.
- **Instant Compilation**: Compiles & runs small programs in **~1.9 ms** and full multi-module apps (~7,000 lines) in **< 100 ms**.
- **Proven on Real Systems**: Already powers a **3D raycasting DOOM engine** (34 KB), a **bootable UEFI graphical OS** ([`punkOS`](https://github.com/punklang-dev/punkOS), 61 KB), and a **native TLS 1.3 + DOM + CSS + Flexbox + SVG + JS web browser** ([`punkWeb`](https://github.com/punklang-dev/punkWeb), 444 KB).

---

## ⚡ Quick Start

```bash
git clone https://github.com/punklang-dev/punk.git
cd punk
./punk --version   # punk 0.5.0
```

Write a clean, zero-boilerplate `.pnk` file:

```punk
// hello.pnk
fn factorial(n: i64) -> i64 {
    if n <= 1 { return 1 }
    return n * factorial(n - 1)
}

fn main() -> i64 {
    let mut sum = 0
    for i in 1..6 {
        let f = factorial(i)
        sum += f
        println("{}! = {}", i, f)
    }
    println("Total = {}", sum)
    return 0
}
```

Compile and run natively:

```bash
./punk hello.pnk                # compile & run in ~1.9 ms
./punkc hello.pnk my_app        # emit standalone ~1.4 KB static ELF64 binary
./my_app && ldd my_app          # -> "not a dynamic executable"
```

---

## 📚 Complete Documentation

The documentation is organized into **9 focused chapters** so you can learn `punk` step by step — from your first program to hacking on the x86-64 compiler:

| Chapter | Topic | Description |
|---|---|---|
| **[Hub](docs/README.md)** | Documentation Index | Full learning path and reference map. |
| **[01](docs/01-getting-started.md)** | Getting Started | CLI commands (`./punk`, `./punkc`), `punk.toml`, and verifying 0-dep ELF64 output. |
| **[02](docs/02-language-basics.md)** | Language Basics | Variables (`let` / `let mut`), operators, `if`/`else`, `while`, `for`, `println`. |
| **[03](docs/03-functions-and-modules.md)** | Functions & Modules | Recursion, `&VecI64` / `&mut VecI64` borrowing, multi-file `import`. |
| **[04](docs/04-data-structures-and-memory.md)** | Data Structures & Memory | `VecI64`, `bytes(...)`, String Pools, Structure-of-Arrays (SoA), zero-GC model. |
| **[05](docs/05-systems-and-syscalls.md)** | Systems & Networking | Raw Linux x86-64 syscalls, TCP/UDP sockets, `sys_getrandom`, X11 framebuffers. |
| **[06](docs/06-uefi-and-baremetal.md)** | UEFI & Bare-Metal | Bootable `BOOTX64.EFI`, `port_in8`/`port_out8`, GOP double-buffering, ESP32. |
| **[07](docs/07-compiler-architecture.md)** | Compiler Architecture | Inside `punkc_boot.pnk`: x86-64 codegen, ELF64/PE32+ emitter, 3-stage fixed point. |
| **[08](docs/08-benchmarks-and-performance.md)** | Benchmarks & Quirks | Binary sizes, differential tests vs `gcc -O3`, performance tips, Alpha syntax notes. |
| **[09](docs/09-ecosystem.md)** | Ecosystem & Contributing | Overview of all 4 repos and how to contribute. |

Quick references: [Specification (`docs/SPEC.md`)](docs/SPEC.md) · [Cheat Sheet (`docs/GUIDE.md`)](docs/GUIDE.md) · [Roadmap (`docs/ROADMAP.md`)](docs/ROADMAP.md).

---

## 🧠 How `punk` Works

```text
  your_code.pnk (+ imports)
            │
            ▼
  ┌─────────────────────────┐
  │   punkc (self-hosted)   │  Lexer → Recursive-Descent Parser → Direct x86-64 Opcodes
  └────────────┬────────────┘
               │
       ┌───────┴────────┐
       ▼                ▼
  Linux ELF64       UEFI PE32+
  (0 libc,          (BOOTX64.EFI,
   raw syscalls)     bare-metal OS)
```

---

## 🌐 The `punk` Ecosystem

Each major project lives in its own clean repository under [**`punklang-dev`**](https://github.com/punklang-dev):

| Repository | What it is | Binary Size | Dependencies |
|---|---|---|---|
| [**`punk`**](https://github.com/punklang-dev/punk) | Core language, self-hosted compiler & 9-chapter docs | ~110 KB | **0** |
| [**`punk-examples`**](https://github.com/punklang-dev/punk-examples) | 3D DOOM, Breakout, Quicksort, Dijkstra, HTTP server, X11, ESP32 | 1.4 – 34 KB | **0** |
| [**`punkOS`**](https://github.com/punklang-dev/punkOS) | Bootable UEFI x86-64 graphical OS with 6 native hardware drivers | 61 KB | **0** |
| [**`punkWeb`**](https://github.com/punklang-dev/punkWeb) | Native web browser (DNS + TLS 1.3 + DOM + CSS + Flex + SVG/PNG/JPEG + JS) | 444 KB | **0** |

---

## 📊 Real-World Footprint

| Program | Compiled Size | `ldd` Output |
|---|---|---|
| `hello.pnk` | **1.4 KB** | `not a dynamic executable` |
| `breakout.pnk` (60fps X11 game) | **9.8 KB** | `not a dynamic executable` |
| `doom.pnk` (60fps 3D raycaster) | **34.4 KB** | `not a dynamic executable` |
| `punkOS` (`BOOTX64.EFI`) | **61 KB** | Bare-metal UEFI PE32+ |
| `punkWeb 1.0` (full browser engine) | **444 KB** | `not a dynamic executable` |

---

## 🔁 Self-Hosting Fixed Point & Verification

Run the full verification suite (19 test suites + differential numerical test against `gcc -O3` + 3-stage bootstrap fixed-point `stage2 == stage3`):

```bash
./verify.sh
```

---

## 📄 License

Dual-licensed under **MIT** ([LICENSE-MIT](LICENSE-MIT)) or **Apache-2.0** ([LICENSE-APACHE](LICENSE-APACHE)), at your option — following the Rust licensing model.

# punk Documentation

Welcome to the official documentation for **punk** — a 100% self-hosted x86-64 systems programming language with **zero C, zero Rust, zero LLVM, zero `libc`, and zero Garbage Collector**.

Every document below is self-contained, practical, and written with real working `.pnk` code examples.

---

## Learning Path

### Part I — Learning the Language
| # | Document | What you will learn |
|---|---|---|
| 1 | [Getting Started](01-getting-started.md) | Building, running, CLI flags (`./punk`, `./punkc`), static ELF64 output, and verifying zero dynamic dependencies. |
| 2 | [Language Basics](02-language-basics.md) | Variables (`let` / `let mut`), operators, `if`/`else`, `while`, `for`, `println`, and control flow. |
| 3 | [Functions & Modules](03-functions-and-modules.md) | Defining functions, recursion, borrowing (`&VecI64` / `&mut VecI64`), and multi-file `import` architecture. |
| 4 | [Data Structures & Memory](04-data-structures-and-memory.md) | `VecI64`, byte strings (`bytes(...)`), Structure-of-Arrays (SoA) design, and the zero-GC memory model. |

### Part II — Systems, OS & Hardware
| # | Document | What you will learn |
|---|---|---|
| 5 | [Systems, Syscalls & Networking](05-systems-and-syscalls.md) | Linux x86-64 syscalls, TCP/UDP sockets, CSPRNG (`sys_getrandom`), X11 framebuffers, and CLI arguments. |
| 6 | [UEFI, Bare-Metal & Embedded](06-uefi-and-baremetal.md) | Bootable UEFI PE32+ (`BOOTX64.EFI`), x86 I/O ports (`port_in8`/`port_out8`), GOP graphics, and ESP32/RISC-V/ARM64. |

### Part III — Internals, Performance & Ecosystem
| # | Document | What you will learn |
|---|---|---|
| 7 | [Compiler Architecture & Self-Hosting](07-compiler-architecture.md) | Inside `selfhost/punkc_boot.pnk`: direct x86-64 machine-code emission, ELF64/PE32+ generation, and the 3-stage fixed point. |
| 8 | [Benchmarks, Performance & Quirks](08-benchmarks-and-performance.md) | Real benchmarks vs C/Rust/Python, optimization patterns, and current Alpha syntax rules to keep in mind. |
| 9 | [The punk Ecosystem](09-ecosystem.md) | How `punk`, `punk-examples`, `punkOS`, and `punkWeb` fit together, plus how to contribute. |

---

## Reference Documents
- [Language Specification (`SPEC.md`)](SPEC.md) — Concise grammar and semantic reference.
- [Quick Guide (`GUIDE.md`)](GUIDE.md) — Compact single-page cheat sheet.
- [Roadmap (`ROADMAP.md`)](ROADMAP.md) — Full milestone history and future plans.

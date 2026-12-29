# 7. Compiler Architecture & Self-Hosting Fixed Point

`punk` is **100% self-hosted**: the compiler (`selfhost/punkc_boot.pnk`) is written in `punk` itself and compiles itself directly to x86-64 machine code — with **no C compiler, no Rust compiler, no LLVM, no assembler (`as`), and no linker (`ld`)**.

---

## Compilation Pipeline

```text
  source.pnk (+ imports)
          │
          ▼
  ┌───────────────────┐
  │   1. Lexer        │  Tokenizes keywords, identifiers, numbers, strings, operators
  └─────────┬─────────┘
            ▼
  ┌───────────────────┐
  │   2. Parser       │  Recursive-descent parser + module import merger
  └─────────┬─────────┘
            ▼
  ┌───────────────────┐
  │   3. Codegen      │  Direct x86-64 machine-code emitter (REX, ModR/M, SIB, rip-rel)
  │   & Patching      │  Resolves forward jumps, function calls, and data offsets
  └─────────┬─────────┘
            ▼
  ┌───────────────────┐
  │   4. Binary       │  Writes raw ELF64 (Linux) or PE32+ (UEFI) headers + sections
  │   Emitter         │  Sets executable permissions directly via syscall
  └─────────┬─────────┘
            ▼
   Standalone Binary (~1.4 KB – 444 KB, 0 dynamic libs)
```

---

## Why Compilation Takes ~2 Milliseconds

Traditional toolchains (`clang`, `rustc`, `gcc`) run dozens of IR lowering passes, external assemblers, and external linkers. `punkc` performs a clean single-pipeline translation directly into an in-memory byte buffer of x86-64 opcodes and writes the final ELF64 file in one shot:

- Small programs (`hello.pnk`): **~1.9 ms** end-to-end (compile + execute).
- Large multi-module applications (`punkWeb 1.0`, ~7,000 lines across 10 files): **< 100 ms**.

---

## The 3-Stage Self-Hosting Fixed Point

A self-hosted compiler proves its own integrity via a **3-stage bootstrap fixed point**:

```bash
# Stage 1: existing compiler compiles the compiler source
./punkc selfhost/punkc_boot.pnk /tmp/stage1

# Stage 2: stage1 compiles the compiler source
/tmp/stage1 selfhost/punkc_boot.pnk /tmp/stage2

# Stage 3: stage2 compiles the compiler source
/tmp/stage2 selfhost/punkc_boot.pnk /tmp/stage3

# Verify byte-for-byte identity:
cmp /tmp/stage2 /tmp/stage3 && echo "FIXED POINT VERIFIED!"
```

When `stage2` and `stage3` are **byte-for-byte identical** (`sha256sum` matches 100%), the compiler is proven to be completely self-consistent and free of bootstrap drift.

You can run the full verification suite (19 test suites + differential test against `gcc -O3` + fixed-point check) at any time:

```bash
./verify.sh
```

---

## Next Steps

Continue to [Chapter 8: Benchmarks, Performance & Quirks](08-benchmarks-and-performance.md).

# 7. Compiler Architecture & Self-Hosting Fixed Point

`punk 0.6.0` is **100% self-hosted**: the entire compiler (`selfhost/punkc_boot.pnk` + 4 modular optimizing backend files) is written in `punk` itself and compiles itself directly to x86-64 machine code — with **no C compiler, no Rust compiler, no LLVM, no assembler (`as`), and no linker (`ld`)**.

---

## 4-Phase Native Optimizing Compilation Pipeline

```text
  source.pnk (+ imports)
          │
          ▼
  ┌──────────────────────────────────────────────────────────┐
  │ Front-End: Lexer, Parser & Static Safety Analyzer        │
  │ (`selfhost/punkc_boot.pnk`)                              │
  │ • Multi-file `import` resolver with cycle deduplication  │
  │ • Ownership, borrow, arity & type validation (`check`)   │
  └──────────────────────────┬───────────────────────────────┘
                             ▼
  ┌──────────────────────────────────────────────────────────┐
  │ Phase 1: TAC IR + CFG Lowering (`selfhost/ir.pnk`)       │
  │ • Flat Structure-of-Arrays Three-Address Code (op,d,a,b) │
  │ • Lowers helper functions & `main()` into clean basic    │
  │   blocks with explicit loop headers, break/continue CFG  │
  └──────────────────────────┬───────────────────────────────┘
                             ▼
  ┌──────────────────────────────────────────────────────────┐
  │ Phase 2: General IR Optimizer (`selfhost/opt.pnk`)       │
  │ 1. Constant Folding & Algebraic Strength Reduction       │
  │ 2. Basic-Block Local CSE / Value Numbering               │
  │ 3. Single-Def Copy Propagation, Dest Folding & 3x DCE    │
  │ 4. Compare-and-Branch Fusion (`JCC`/`JCC_IMM`) + CFG     │
  │    Branch Inversion (`JCC; JMP; LABEL` elimination)      │
  │ 5. Natural Loop Detection, General LICM, Positivity      │
  │    Dataflow + Unit/Constant/Variable-Stride BCE, and     │
  │    General 128-bit SSE2 Loop Auto-Vectorization          │
  │ 6. General Tail-Call Optimization (`IR_TAILCALL`)        │
  └──────────────────────────┬───────────────────────────────┘
                             ▼
  ┌──────────────────────────────────────────────────────────┐
  │ Phase 3: Linear Scan RegAlloc (`selfhost/regalloc.pnk`)  │
  │ • Liveness analysis with 3-sweep loop-interval extension │
  │ • Poletto & Sarkar Linear Scan across 11 x86-64 HW regs  │
  │   (6 caller-saved + 5 callee-saved; %r12 gated for UEFI) │
  │ • ABI register coalescing hints & loop-depth spill costs │
  └──────────────────────────┬───────────────────────────────┘
                             ▼
  ┌──────────────────────────────────────────────────────────┐
  │ Phase 4: x86-64 + Binary Emitter (`selfhost/ir_x86.pnk`) │
  │ • General IR Shrink-Wrapping (zero-frame base-case ret)  │
  │ • Direct reg-to-reg ALU, `lea` fusion, direct SIB memory │
  │   (`mov (%base,%idx,8)`), branchless `cmov` min/max      │
  │ • Hardware `popcnt`, 128-bit SSE2 SIMD, `jmp rel32` TCO  │
  │ • 16-byte loop alignment & 2-byte short backward jumps   │
  │ • Direct raw ELF64 (Linux) or PE32+ (UEFI) output        │
  └──────────────────────────┬───────────────────────────────┘
                             ▼
   Standalone Static Binary (~1.2 KB – 444 KB, 0 dynamic libs)
```

Functions using constructs outside the TAC IR subset (such as structs, closures, UEFI inline I/O, or multi-placeholder format strings) transparently fall back to the direct x86-64 emitter in `punkc_boot.pnk` with zero overhead.

---

## Why Compilation Takes ~1.3–2.0 Milliseconds

Traditional toolchains (`clang`, `rustc`, `gcc`) invoke multi-process driver pipelines, external assemblers, and dynamic linkers. `punkc` keeps the entire 4-phase IR, optimizer, register allocator, and machine-code byte buffer in flat `VecI64` arrays in memory and writes the final ELF64 or PE32+ executable via a single `sys_write`:

- Small programs (`hello.pnk`, `nqueens.pnk`, `mandelbrot.pnk`): **1.3–2.0 ms** total compile time.
- Full compiler self-compilation (`~8,700` lines across 5 files): **< 250 ms**.

---

## UEFI Bare-Metal Register Safety

Linux ELF64 executables have full access to all 11 allocatable hardware registers (including `%r12`). When compiling with `--target=uefi`, `emit_uefi_entry` reserves `%r12` for the UEFI system table context pointer; `punkc` automatically detects the target prologue and restricts `%r12` from register allocation so bare-metal UEFI binaries (`BOOTX64.EFI`) remain 100% ABI-safe.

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

When `stage2` and `stage3` are **byte-for-byte identical** (`sha256sum` matches 100%), the compiler is proven self-consistent and free of bootstrap drift.

Run the entire verification suite (**20 test suites + `punk check` + differential test vs `gcc -O3` + fixed-point check**) at any time:

```bash
./verify.sh
```

---

## Next Steps

Continue to [Chapter 8: Benchmarks & Performance](08-benchmarks-and-performance.md).

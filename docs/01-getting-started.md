# 1. Getting Started with punk

This guide gets you from cloning the repository to compiling and running standalone, zero-dependency x86-64 Linux binaries in under 30 seconds.

---

## Requirements

- **OS**: Linux on x86-64 (64-bit).
- **Dependencies**: **None.** You do not need `gcc`, `clang`, `rustc`, `llvm`, `nasm`, `as`, `ld`, or `libc` headers. The `punk` compiler is a standalone static binary that emits x86-64 machine code and ELF64/PE32+ headers directly.

---

## Quick Setup

```bash
git clone https://github.com/punklang-dev/punk.git
cd punk
./punk --version
```

You should see:
```text
punk 0.6.0 (100% self-hosted 4-phase optimizing x86-64 compiler, 0 LLVM, 0 libc, 0 GC)
```

---

## Your First Program

Create a file named `hello.pnk`:

```punk
fn main() -> i64 {
    let year = 2026
    println("Hello from native x86-64 punk!")
    println("Year: {}", year)
    return 0
}
```

### Compile and Run in One Step

```bash
./punk hello.pnk
```

`./punk` compiles `hello.pnk` directly to a native ELF64 binary and executes it in **~2 milliseconds**.

### Compile to a Standalone Binary

Use `./punkc <input.pnk> <output_binary>` (or `./punk <input.pnk> <output_binary>`):

```bash
./punkc hello.pnk hello
./hello
```

### Verify Zero Dependencies

Check the generated executable with `ls` and `ldd`:

```bash
ls -lh hello
ldd hello
```

Output:
```text
-rwxr-xr-x 1 user user 1.4K ... hello
	not a dynamic executable
```

Your binary is **~1.4 KB**, completely static, and talks directly to the Linux kernel via `syscall` instructions — no `libc.so.6`, no dynamic linker (`ld-linux-x86-64.so.2`), no runtime VM.

---

## Compiler CLI Reference

| Command | Description |
|---|---|
| `./punk check file.pnk` | Validate syntax, types, arity, and ownership/borrow rules without emitting a binary. |
| `./punk file.pnk` | Compile to a temporary ELF64 binary and run immediately. |
| `./punk file.pnk out_bin` | Compile `file.pnk` into standalone ELF64 executable `out_bin`. |
| `./punkc file.pnk out_bin` | Direct self-hosted compiler invocation (positional `<input> <output>`). |
| `./punk build` | Build a project defined by a `punk.toml` manifest in the current directory. |
| `./punk --version` | Print the compiler version. |
| `./verify.sh` | Run all 20 compiler test suites, `punk check`, differential test vs `gcc -O3`, and 3-stage self-hosting fixed-point proof. |

---

## Project Manifest (`punk.toml`)

For multi-file projects, place a `punk.toml` file in the project root:

```toml
name = "my_app"
version = "0.1.0"
entry = "src/main.pnk"
```

Then run:
```bash
./punk build
```

---

## Next Steps

Continue to [Chapter 2: Language Basics](02-language-basics.md).

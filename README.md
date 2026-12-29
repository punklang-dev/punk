<div align="center">

<img src="assets/punk-logo.svg" alt="punk logo" width="150" height="150" />

# punk

**No C. No Rust. No LLVM. No `libc`. No Garbage Collector.**  
**A 100% self-hosted programming language built from scratch — as simple as Python, native x86-64 machine speed.**

[![Version](https://img.shields.io/badge/version-0.5.0%20Alpha-111111?style=flat-square)](docs/ROADMAP.md)
[![Self-Hosted](https://img.shields.io/badge/self--hosted-100%25%20fixed%20point-00c853?style=flat-square)](#self-hosting-fixed-point)
[![Zero Deps](https://img.shields.io/badge/deps-0%20LLVM%20%7C%200%20libc%20%7C%200%20GC-ff5252?style=flat-square)](#why-punk)
[![License](https://img.shields.io/badge/license-MIT%20%2F%20Apache--2.0-2979ff?style=flat-square)](#license)

[Quick Start](#-quick-start) · [3D DOOM in 34 KB](#-3d-doom-in-34-kb-0-libc-0-libx11) · [Benchmarks](#-real-benchmarks) · [Guide](docs/GUIDE.md) · [Roadmap](docs/ROADMAP.md) · [Español](README.es.md)

</div>

---

## ⚡ Quick Start

Write zero-boilerplate code and run it in **~1.9 ms** (compiled on the fly to a native ELF64 binary):

```punk
// examples/hello.pnk
let nombre = 42
let doble = nombre * 2
println("Hola desde punk nativo x86-64!")
println("42 * 2 = {}", doble)

let mut suma = 0
for i in 1..11 {
    suma += i
}
println("Suma del 1 al 10 = {}", suma)
```

```bash
./punk examples/hello.pnk                     # compile & run in ~1.9 ms
./punk examples/hello.pnk my_app && ./my_app  # build a ~1.4 KB static ELF64 binary
./punk --version                               # punk 0.5.0
```

---

## 🔥 3D DOOM in 34 KB (0 `libc`, 0 `libX11`, Zero Flicker)

`punk` ships with **punk-DOOM** ([examples/doom.pnk](examples/doom.pnk)) — a full 60fps 3D raycasting FPS built in 100% pure `punk` with **double-buffered X11 Pixmap blitting (`x11_blit_2x` + `CopyArea`)**, procedural 16×16 wall textures, distance fog, Z-buffered pixel-art **Imps with AI & flying fireballs**, medkits, pixel-art shotgun with recoil/muzzle flash, minimap, and a classic DOOM status bar — all inside a **34.4 KB** static executable:

```bash
./punk examples/doom.pnk /tmp/punk_doom && /tmp/punk_doom "$XAUTHORITY"
```

> **Controls:** `W`/`S` or `↑`/`↓` (move) · `A`/`D` or `←`/`→` (turn) · `SPACE` (shoot) · `ESC` (quit).

Also included: **punk Breakout** ([examples/breakout.pnk](examples/breakout.pnk)), a playable 60fps 2D X11 game in **9.8 KB**:

```bash
./punk examples/breakout.pnk /tmp/punk_breakout && /tmp/punk_breakout "$XAUTHORITY"
```

---

## 🏁 Real Benchmarks

Median timings on Linux x86-64 comparing **`punk`** against **`gcc -O3`**, **`rustc -O3`**, and **`python3`**:

| Benchmark | **`punk`** | `gcc -O3` | `rustc -O3` | `python3` |
| --- | ---: | ---: | ---: | ---: |
| **`fib_rec(40)`** | **83.1 ms** *(1.3 KB)* | 134.7 ms *(16 KB)* | 202.8 ms *(4.5 MB)* | — |
| **`loop_100M`** | **0.33 ms** *(1.3 KB)* | 0.69 ms *(16 KB)* | 0.80 ms *(4.5 MB)* | — |
| **`sieve_100k`** | **1.11 ms** *(1.7 KB)* | 1.20 ms *(16 KB)* | 2.69 ms *(4.5 MB)* | 21.92 ms |
| **`simd_200M_adds`** | **1.19 ms** *(1.6 KB)* | 1.45 ms *(16 KB)* | **1.15 ms** *(4.5 MB)* | — |
| **Direct script (`hello`)** | **1.96 ms** | — | — | 10.20 ms |
| **Compile time** | **1.2–2.5 ms** | 39–68 ms | 61–96 ms | — |

> **Full honesty:** `punk` is in **v0.5.0 (Alpha)**. On this suite it beats `gcc -O3` 4/4 and `rustc -O3` 3/4 (+ tie) while compiling 25×–56× faster; on arbitrary large codebases, a full global SSA optimizer is still part of the [v1.0 Roadmap](docs/ROADMAP.md).

---

## 🧠 Why `punk`?

| | `punk` | C (`gcc`) | Rust (`rustc`) | Python |
| --- | :---: | :---: | :---: | :---: |
| **Zero external deps (`0 LLVM`, `0 libc`)** | ✅ | ❌ | ❌ | ❌ |
| **Static binaries in ~1–10 KB** | ✅ | ⚠️ ~16 KB | ❌ ~4.5 MB | ❌ |
| **Direct script mode (`./punk file.pnk`)** | ✅ | ❌ | ❌ | ✅ |
| **Memory safety (ownership + RAII + OOB)** | ✅ | ❌ | ✅ | ✅ *(GC)* |
| **~1–2 ms compilation** | ✅ | ❌ | ❌ | — |

---

## 🛠️ What's in v0.5.0

- **Clean, expressive syntax:** zero-boilerplate script mode (no `fn main()` required), multi-file `import "path.pnk"` with cycle detection, `struct`, `enum`, `match`, `unsafe`, `for`, `while`, and unlimited System V AMD64 ABI function parameters.
- **Compile-time & runtime safety:**
  - Active borrow checker, static type checker, and arity checker with exact `[line:col]` diagnostics (`E001`–`E004`, `E020`–`E025`, `E030`–`E031`, `E040`, `E050` multi-error AST recovery).
  - **Automatic lexical-scope RAII `drop`** (`SYS_munmap` LIFO, zero GC).
  - Deterministic runtime traps: `101` OOB, `102` `assert`, `103` div/mod by 0, `104` hardware `OF` overflow, `105` `unwrap(None)`, `106` `unwrap_ok(Err)`.
- **Data & hardware primitives:** UTF-8 byte strings (`bytes`, `print_str`, `str_eq`), `VecI64` (inline bounds-checked `v[i]`, `vec_filled` via `rep stosq`, 4× unrolled SSE2 `vec_sum_simd` + LICM), `Option`, `Result`, native IEEE-754 `f64` SSE2 + `print_f64()`.
- **Systems, networking & built-in tooling:**
  - Zero-`libc` TCP IPv4 + HTTP/1.1 server/client ([examples/http_server.pnk](examples/http_server.pnk)), `fork`/`wait`.
  - Live **JSON-RPC 2.0 stdio LSP server** ([selfhost/punk_lsp_stdio.pnk](selfhost/punk_lsp_stdio.pnk)).
  - All-in-one CLI: `./punk init`, `./punk build` (`punk.toml` + `punk.lock`), `./punk fmt`, `./punk test`, `./punk ast`, `./punk --ssa`.
- **Multi-target & embedded:**
  - `--target=elf|bin|wasm|rv32|arm64|pe32|macho|esp32c3`
  - WebAssembly verified live in Node.js and bare-metal RISC-V `0xE9` firmware image for **ESP32-C3** ([examples/esp32_blink.pnk](examples/esp32_blink.pnk)).

---

## 🔁 Self-Hosting Fixed Point & Verification

The compiler ([selfhost/punkc_boot.pnk](selfhost/punkc_boot.pnk)) compiles itself across 3 generations and produces **byte-for-byte identical binaries** (`stage2 == stage3`):

```bash
./verify.sh                # 19 suites + differential test vs gcc -O3 + fixed-point bootstrap
./examples/verify_par.sh   # 18 modules compiled in parallel
```

---

## 🤝 Contributing

Want to help push `punk` toward **v1.0** (global SSA optimizer, generics, traits, Wayland/Win32/Cocoa, full multi-arch backends)?  
Read [CONTRIBUTING.md](CONTRIBUTING.md) and check out [docs/ROADMAP.md](docs/ROADMAP.md).

## 📄 License

Dual-licensed (Rust-style), at your option, under either of:

- **Apache License, Version 2.0** ([LICENSE-APACHE](LICENSE-APACHE))
- **MIT License** ([LICENSE-MIT](LICENSE-MIT))

Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in the project shall be dual-licensed as above (`MIT OR Apache-2.0`), without any additional terms or conditions.

---

## Ecosystem (`punklang-dev`)

Each major project built in **punk** lives in its own dedicated repository:

| Repository | Description |
|---|---|
| **[`punklang-dev/punk`](https://github.com/punklang-dev/punk)** | Core 100% self-hosted x86-64 language & compiler (`./punk`) |
| **[`punklang-dev/punk-examples`](https://github.com/punklang-dev/punk-examples)** | DOOM 3D raycaster, Breakout, HTTP server, X11, ESP32 & benchmarks |
| **[`punklang-dev/punkOS`](https://github.com/punklang-dev/punkOS)** | Bootable UEFI x86-64 graphical OS (RAM double-buffering, 6 hardware drivers) |
| **[`punklang-dev/punkWeb`](https://github.com/punklang-dev/punkWeb)** | 169 KB zero-dependency web browser (native TLS 1.3, DNS, PNG/DEFLATE, SDF vector font) |

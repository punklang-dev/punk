# punk Language & Compiler Guide (v0.5.0)

Welcome to **punk** — a 100% self-hosted systems and desktop programming language built from scratch in x86-64 machine code with **zero C, zero Rust, zero LLVM, zero `as`/`ld`, zero `libc`, and zero Garbage Collector**.

---

## 1. Running & Compiling Programs

`punk` supports both instant script execution and standalone static ELF64 compilation:

```bash
# Run directly (compiles to a temporary ELF64, runs, and cleans up in ~1.9 ms)
./punk examples/hello.pnk

# Compile to a standalone static Linux x86-64 executable
./punk examples/hello.pnk my_app
./my_app
```

### CLI Reference

| Command | Description |
| --- | --- |
| `./punk <file.pnk>` | Compile & run immediately (script mode or `fn main()`) |
| `./punk <in.pnk> <out>` | Compile to static ELF64 executable `<out>` |
| `./punk --target=<t> <in> <out>` | Cross-compile (`elf`, `bin`, `wasm`, `rv32`, `arm64`, `pe32`, `macho`, `esp32c3`) |
| `./punk --ssa <in.pnk> <out>` | Compile via AST → SSA → Constant Folding / CSE / DCE → ELF64 |
| `./punk ast <file.pnk>` | Parse into explicit AST with multi-error recovery (`E050`) |
| `./punk fmt <file.pnk>` | Check delimiter balance (`{}`, `()`, `[]`) & line/byte stats (`E040`) |
| `./punk test <file.pnk>` | Compile & run assertions (`TEST PASS` / `TEST FAIL`) |
| `./punk init` | Create `punk.toml` and `punk.lock` in the current directory |
| `./punk build` | Build the `entry` in `punk.toml` → `punk_app` and update `punk.lock` |
| `./punk --version` / `--help` | Show version and CLI usage |

---

## 2. Language Syntax

### Zero-Boilerplate Script Mode
You do not need `fn main()` for scripts — top-level statements run directly, even alongside `fn`, `struct`, `enum`, and `const` definitions:

```punk
const SCALE = 2

fn double_it(x: i64) -> i64 {
    return x * SCALE
}

let answer = double_it(21)
println("Answer = {}", answer)
```

### Variables & Immutability
Variables are **immutable by default**. Attempting to reassign a `let` variable without `mut` triggers compile-time error **`E023`**:

```punk
let x = 10          // immutable
let mut y = 20      // mutable
y += 5              // ok: += -= *= /= %= &= |= ^= <<= >>=
```

### Control Flow
```punk
if x < 10 {
    println("small")
} else if x == 10 {
    println("ten")
} else {
    println("large")
}

for i in 0..10 {
    println("i = {}", i)
}

let mut n = 5
while n > 0 {
    if n == 2 { break }
    n -= 1
}

match n {
    0 => { println("zero") }
    2 => { println("two") }
    _ => { println("other") }
}
```

### Structs, Enums & Multi-File Imports
```punk
import "path/to/utils.pnk"

enum State { Idle, Running, Done }

struct Vec2 {
    x: i64,
    y: i64,
}

let mut p = Vec2 { x: 3, y: 4 }
p.x += 10
println("({}, {})", p.x, p.y)
```

---

## 3. Memory Safety, Ownership & Automatic RAII

`punk` enforces memory safety **without a Garbage Collector**:

1. **Move semantics (`E020`–`E024`):** Heap-backed `VecI64` values are moved on `let w = v`. Using, borrowing, assigning, or moving `v` afterward aborts compilation with `[line:col] error[E020..E024]`.
2. **Aliasing XOR mutability (`E025`):** Passing two simultaneous `&mut` references to the same variable in a call (`f(&mut v, &mut v)`) is rejected at compile time.
3. **Static type & arity checks (`E030`–`E031`):** Type mismatches on annotated `let` bindings and wrong argument counts on function calls fail at compile time with `exit 4`.
4. **Automatic lexical-scope RAII `drop`:** Every owned `VecI64` created via `vec_new()`, `vec_filled()`, or `bytes()` is automatically unmapped (`SYS_munmap`) in LIFO order when leaving its `{ ... }` block or returning.
5. **Deterministic runtime traps:**
   - `exit 101`: Out-of-bounds vector access (`v[i]`, `vec_get`, `vec_set`, `vec_pop`)
   - `exit 102`: Failed `assert(cond)`
   - `exit 103`: Division or modulo by zero (`/` and `%`, preventing `SIGFPE`)
   - `exit 104`: Hardware `OF` signed integer overflow (`checked_add`, `checked_sub`, `checked_mul`)
   - `exit 105`: `unwrap(None())`
   - `exit 106`: `unwrap_ok(Err(code))`

---

## 4. Built-in Primitives (Zero `libc`)

### Vectors & UTF-8 Strings
- `vec_new()`, `vec_filled(n, val)` *(single `mmap` + hardware `rep stosq`)*
- `vec_push(&mut v, x)`, `vec_pop(&mut v)`, `vec_get(&v, i)`, `vec_set(&mut v, i, x)`, `v[i]`, `vec_len(&v)`, `vec_clear(&mut v)`, `vec_free(&mut v)`
- `vec_sum_simd(&v)` *(4× unrolled 128-bit SSE2 `paddq`)*
- `let s = bytes("UTF-8 text")`, `print_str(&s)`, `str_eq(&a, &b)`

### IEEE-754 `f64` (Hardware SSE2)
- Decimal literals (`3.5`, `0.25`) + `f64_from_i64`, `f64_to_i64`, `print_f64`
- `f64_add`, `f64_sub`, `f64_mul`, `f64_div`, `f64_sqrt`, `f64_neg`, `f64_abs`, `f64_min`, `f64_max`, `f64_lt`, `f64_gt`, `f64_eq`

### `Option` & `Result` (Zero Heap)
- `Some(v)`, `None()`, `is_some(x)`, `is_none(x)`, `unwrap(x)`
- `Ok(v)`, `Err(code)`, `is_ok(x)`, `is_err(x)`, `err_code(x)`, `unwrap_ok(x)`

### Math, OS, Networking & X11 Graphics
- Math: `abs(x)`, `min(a, b)`, `max(a, b)`, `popcnt(x)`, `checked_add`, `checked_sub`, `checked_mul`, `assert(cond)`
- OS / Time: `argc()`, `argv_read(i, &mut v)`, `fs_read_vpath(&p, &mut out)`, `fs_write_vpath(&p, &data)`, `time_ms()`, `sleep_ms(ms)`, `rdtsc()`, `getpid()`, `sys_fork()`, `sys_wait(pid)`, `exit_code(n)`
- Sockets / X11: `tcp_listen(port)`, `tcp_accept(fd)`, `tcp_connect_local(port)`, `x11_connect()`, `x11_blit_2x(fd, drawable, gc, &fb)`, `fd_poll_read(fd)`, `sys_read_byte(fd)`, `sys_write_byte(fd, b)`, `sys_close(fd)`

---

## 5. Showcase Examples

| Example | Description | How to Run |
| --- | --- | --- |
| [examples/hello.pnk](../examples/hello.pnk) | Zero-boilerplate script | `./punk examples/hello.pnk` |
| [examples/doom.pnk](../examples/doom.pnk) | **34.4 KB 3D DOOM-style FPS** (double-buffered Pixmap, textures, Z-buffered Imps, fireballs, HUD) | `./punk examples/doom.pnk /tmp/punk_doom && /tmp/punk_doom "$XAUTHORITY"` |
| [examples/breakout.pnk](../examples/breakout.pnk) | **9.8 KB 2D Breakout** (60fps X11, bitmap HUD) | `./punk examples/breakout.pnk /tmp/punk_breakout && /tmp/punk_breakout "$XAUTHORITY"` |
| [examples/http_server.pnk](../examples/http_server.pnk) | Zero-`libc` TCP + HTTP/1.1 loopback server & client | `./punk examples/http_server.pnk` |
| [examples/esp32_blink.pnk](../examples/esp32_blink.pnk) | Bare-metal RISC-V `RV32IM` + Espressif `0xE9` firmware for ESP32-C3 | `./punk --target=esp32c3 examples/esp32_blink.pnk /tmp/esp32c3.bin` |
| [selfhost/punk_lsp_stdio.pnk](../selfhost/punk_lsp_stdio.pnk) | Live JSON-RPC 2.0 stdio LSP server | `./punk selfhost/punk_lsp_stdio.pnk /tmp/punk_lsp` |

---

## 6. How Self-Hosting Works

The entire compiler lives in [selfhost/punkc_boot.pnk](../selfhost/punkc_boot.pnk). You can rebuild the compiler from itself and verify byte-for-byte reproducibility at any time:

```bash
./punk selfhost/punkc_boot.pnk /tmp/s1
/tmp/s1 selfhost/punkc_boot.pnk /tmp/s2
/tmp/s2 selfhost/punkc_boot.pnk /tmp/s3
cmp /tmp/s2 /tmp/s3 && echo "Byte-for-byte fixed point verified!"
```

<div align="center">

<img src="assets/punk-logo.svg" alt="punk logo" width="150" height="150" />

# punk

**Sin C. Sin Rust. Sin LLVM. Sin `libc`. Sin *Garbage Collector*.**  
**Un lenguaje de programación 100 % *self-hosted* desde cero — tan sencillo como Python, velocidad de máquina x86-64.**

[![Version](https://img.shields.io/badge/version-0.5.0%20Alfa-111111?style=flat-square)](docs/ROADMAP.md)
[![Self-Hosted](https://img.shields.io/badge/self--hosted-100%25%20fixed%20point-00c853?style=flat-square)](#punto-fijo-self-hosting)
[![Zero Deps](https://img.shields.io/badge/deps-0%20LLVM%20%7C%200%20libc%20%7C%200%20GC-ff5252?style=flat-square)](#por-qué-punk)
[![License](https://img.shields.io/badge/license-MIT%20%2F%20Apache--2.0-2979ff?style=flat-square)](#licencia)

[Inicio rápido](#-inicio-rápido) · [DOOM 3D en 34 KB](#-doom-3d-en-34-kb-0-libc-0-libx11) · [Benchmarks](#-benchmarks-reales) · [Guía](docs/GUIDE.md) · [Roadmap](docs/ROADMAP.md) · [English](README.md)

</div>

---

## ⚡ Inicio rápido

Escribe código sin *boilerplate* y ejecútalo en **~1.9 ms** (compilado al vuelo a ELF64 nativo):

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
./punk examples/hello.pnk                     # compila y ejecuta en ~1.9 ms
./punk examples/hello.pnk mi_app && ./mi_app  # genera ejecutable estático de ~1.4 KB
./punk --version                               # punk 0.5.0
```

---

## 🔥 DOOM 3D en 34 KB (0 `libc`, 0 `libX11`, cero parpadeo)

`punk` incluye **punk-DOOM** ([examples/doom.pnk](examples/doom.pnk)): un motor 3D raycasting FPS completo a 60fps en 100 % `punk` puro con **doble búfer X11 `Pixmap` (`x11_blit_2x` + `CopyArea`)**, texturas procedurales 16×16, niebla por distancia, **Imps pixel-art con Z-buffer, IA y bolas de fuego**, botiquines, escopeta con retroceso y fogonazo, minimapa y barra HUD clásica — todo en un binario estático de **34.4 KB**:

```bash
./punk examples/doom.pnk /tmp/punk_doom && /tmp/punk_doom "$XAUTHORITY"
```

> **Controles:** `W`/`S` o `↑`/`↓` (mover) · `A`/`D` o `←`/`→` (girar) · `ESPACIO` (disparar) · `ESC` (salir).

También incluye **punk Breakout** ([examples/breakout.pnk](examples/breakout.pnk)), juego 2D nativo en X11 en **9.8 KB**:

```bash
./punk examples/breakout.pnk /tmp/punk_breakout && /tmp/punk_breakout "$XAUTHORITY"
```

---

## 🏁 Benchmarks reales

Mediana en Linux x86-64 comparando **`punk`** frente a **`gcc -O3`**, **`rustc -O3`** y **`python3`**:

| Benchmark | **`punk`** | `gcc -O3` | `rustc -O3` | `python3` |
| --- | ---: | ---: | ---: | ---: |
| **`fib_rec(40)`** | **83.1 ms** *(1.3 KB)* | 134.7 ms *(16 KB)* | 202.8 ms *(4.5 MB)* | — |
| **`loop_100M`** | **0.33 ms** *(1.3 KB)* | 0.69 ms *(16 KB)* | 0.80 ms *(4.5 MB)* | — |
| **`sieve_100k`** | **1.11 ms** *(1.7 KB)* | 1.20 ms *(16 KB)* | 2.69 ms *(4.5 MB)* | 21.92 ms |
| **`simd_200M_adds`** | **1.19 ms** *(1.6 KB)* | 1.45 ms *(16 KB)* | **1.15 ms** *(4.5 MB)* | — |
| **Script directo (`hello`)** | **1.96 ms** | — | — | 10.20 ms |
| **Tiempo de compilación** | **1.2–2.5 ms** | 39–68 ms | 61–96 ms | — |

> **Transparencia:** `punk` está en **v0.5.0 (Alfa)**. En esta batería ya gana 4/4 a `gcc -O3` y 3/4 (+ empate) a `rustc -O3` compilando 25×–56× más rápido; en programas arbitrarios gigantes todavía falta completar el optimizador SSA global de la [Visión v1.0](docs/ROADMAP.md).

---

## 🧠 ¿Por qué `punk`?

| | `punk` | C (`gcc`) | Rust (`rustc`) | Python |
| --- | :---: | :---: | :---: | :---: |
| **Sin dependencias externas (`0 LLVM`, `0 libc`)** | ✅ | ❌ | ❌ | ❌ |
| **Binarios estáticos de ~1–10 KB** | ✅ | ⚠️ ~16 KB | ❌ ~4.5 MB | ❌ |
| **Modo script directo (`./punk file.pnk`)** | ✅ | ❌ | ❌ | ✅ |
| **Seguridad de memoria (*ownership* + RAII + OOB)** | ✅ | ❌ | ✅ | ✅ *(GC)* |
| **Compilación en ~1–2 ms** | ✅ | ❌ | ❌ | — |

---

## 🛠️ Qué incluye v0.5.0

- **Lenguaje limpio y expresivo:** modo script sin `fn main()`, `import "ruta.pnk"` multi-archivo con ciclos, `struct`, `enum`, `match`, `unsafe`, `for`, `while`, funciones con parámetros sin límite fijo (ABI System V AMD64).
- **Seguridad real en cada compilación y ejecución:**
  - *Borrow checker* + verificador de tipos + aridad con `[linea:col]` (`E001`–`E004`, `E020`–`E025`, `E030`–`E031`, `E040`, `E050` AST multi-error).
  - **RAII automático por ámbito léxico** (`SYS_munmap` LIFO, cero GC).
  - Traps deterministas de runtime: `101` OOB, `102` `assert`, `103` div/mod por 0, `104` overflow `OF`, `105` `unwrap(None)`, `106` `unwrap_ok(Err)`.
- **Hardware y datos:** cadenas UTF-8 (`bytes`, `print_str`, `str_eq`), `VecI64` (`v[i]` *inline*, `vec_filled` `rep stosq`, `vec_sum_simd` SSE2 4× desenrollado + LICM), `Option`, `Result`, IEEE-754 `f64` SSE2 nativo + `print_f64()`.
- **Sistemas, red y herramientas integradas:**
  - TCP IPv4 + servidor/cliente HTTP/1.1 sin `libc` ([examples/http_server.pnk](examples/http_server.pnk)), `fork`/`wait`.
  - Servidor **LSP JSON-RPC 2.0 por `stdio`** ([selfhost/punk_lsp_stdio.pnk](selfhost/punk_lsp_stdio.pnk)).
  - CLI todo-en-uno: `./punk init`, `./punk build` (`punk.toml` + `punk.lock`), `./punk fmt`, `./punk test`, `./punk ast`, `./punk --ssa`.
- **Multi-target y embebidos:**
  - `--target=elf|bin|wasm|rv32|arm64|pe32|macho|esp32c3`
  - WebAssembly ejecutado en vivo en Node.js y firmware *bare-metal* RISC-V `0xE9` para **ESP32-C3** ([examples/esp32_blink.pnk](examples/esp32_blink.pnk)).

---

## 🔁 Punto fijo (*self-hosting*) y verificación

El compilador (`selfhost/punkc_boot.pnk`) se compila a sí mismo en 3 generaciones y produce **exactamente el mismo binario byte a byte**:

```bash
./verify.sh                # 19 suites + test diferencial vs gcc -O3 + punto fijo
./examples/verify_par.sh   # 18 módulos compilados en paralelo
```

---

## 🤝 Contribuir

¿Quieres ayudar a llevar `punk` hacia **v1.0** (SSA global, genéricos, traits, Wayland/Win32/Cocoa, backends completos)?  
Lee [CONTRIBUTING.md](CONTRIBUTING.md) y revisa [docs/ROADMAP.md](docs/ROADMAP.md).

## 📄 Licencia

Distribuido bajo licencia dual (estilo Rust), a tu elección:

- **Apache License, Version 2.0** ([LICENSE-APACHE](LICENSE-APACHE))
- **MIT License** ([LICENSE-MIT](LICENSE-MIT))

Salvo que indiques explícitamente lo contrario, cualquier contribución enviada al proyecto se entenderá bajo esta misma licencia dual (`MIT OR Apache-2.0`).

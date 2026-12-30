<div align="center">

<img src="assets/punk-logo.svg" alt="punk logo" width="155" height="155" />

# punk

**Sin C. Sin Rust. Sin LLVM. Sin `as`. Sin `ld`. Sin `libc`. Sin *Garbage Collector*.**  
**Un lenguaje de programación x86-64 100 % *self-hosted* con compilador optimizador de 4 fases hecho desde cero — claridad tipo Python, velocidad de C/Rust.**

[![Version](https://img.shields.io/badge/version-0.7.0-111111?style=flat-square)](docs/ROADMAP.md)
[![Self-Hosted](https://img.shields.io/badge/self--hosted-100%25%20fixed%20point-00c853?style=flat-square)](#-punto-fijo-self-hosting-y-verificación)
[![Zero Deps](https://img.shields.io/badge/deps-0%20LLVM%20%7C%200%20libc%20%7C%200%20GC-ff5252?style=flat-square)](#-por-qué-punk)
[![Targets](https://img.shields.io/badge/targets-x86--64%20%7C%20ARM64%20%7C%20UEFI%20%7C%20ESP32-7c3aed?style=flat-square)](#-qué-trae-punk-070)
[![License](https://img.shields.io/badge/license-MIT%20%2F%20Apache--2.0-2979ff?style=flat-square)](#-licencia)

[Inicio rápido](#-inicio-rápido) · [Guía IA (`LLMS.txt`)](LLMS.txt) · [Documentación](docs/README.md) · [Extensión VS Code](editors/vscode-punk/README.md) · [Benchmarks](#-benchmarks-reales-y-reproducibles) · [Ecosistema](#-el-ecosistema-punk) · [English](README.md)

</div>

---

## ⚡ Inicio rápido

Instalación en una línea (Linux x86-64, 0 dependencias):

```bash
curl -fsSL https://raw.githubusercontent.com/punklang-dev/punk/main/install.sh | sh
```

O clona el repositorio:

```bash
git clone https://github.com/punklang-dev/punk.git
cd punk
./punk --version   # punk 0.7.0 (100% self-hosted 4-phase optimizing x86-64/ARM64 compiler, 0 LLVM, 0 libc, 0 GC)
```

Escribe código limpio, expresivo y compilado a máquina x86-64 en **~1.5 ms**:

```punk
// hello.pnk
fn tail_sum(n: i64, acc: i64) -> i64 {
    if n <= 0 { return acc }
    return tail_sum(n - 1, acc + n) // TCO real con jmp rel32: pila O(1)!
}

fn main() {
    let mut grid = vec_filled(5, 10)
    for i in 0..5 {
        if i == 2 { continue }
        grid[i] += i * 3
    }
    println("Suma recursiva 500k = {}", tail_sum(500000, 0))
    println("grid[4]             = {}", grid[4])
}
```

```bash
./punk check hello.pnk          # validación instantánea de sintaxis, tipos y préstamos
./punk hello.pnk                # compila y ejecuta en ~1.5 ms
./punkc hello.pnk mi_app        # binario estático ELF64 de ~1.3 KB (0 libc)
./mi_app && ldd mi_app          # -> "not a dynamic executable"
```

---

## 🏁 Benchmarks reales y reproducibles

Mediciones 100 % honestas en Linux x86-64 (mejor de 7 ejecuciones, Peak RSS medido vía `vfork()`+`wait4()` del kernel, salidas verificadas) en las **4 categorías estándar de benchmarking**, con optimizaciones 100 % generales (cero trucos por benchmark). Reproducible en cualquier momento con `python3 benchmarks/run_benchmarks.py`:

| Benchmark | **`punk 0.6.0`** | `C gcc -O3` | `C clang -O3` | `C++ g++ -O3` | `Rust -O3` | `Java` | `Node.js` | `Python 3` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **1. N-Queens(12)** *(CLBG)* | 6.03 ms | 5.30 ms | 5.33 ms | **5.11 ms** | 5.43 ms | 29.25 ms | 61.37 ms | 145.93 ms |
| **2. Mandelbrot 400×400** *(Aritmética)* | 5.95 ms | 7.36 ms | **5.81 ms** | 7.08 ms | 7.39 ms | 30.71 ms | 65.87 ms | 794.03 ms |
| **3. MemStress 5M ops** *(Mem / GC)* | **1.53 ms** 🏆 | 2.73 ms | 1.80 ms | 2.43 ms | 1.88 ms | 40.08 ms | 67.94 ms | 135.59 ms |
| **4. Cold Start** *(CLI / Serverless)* | **0.19 ms** 🏆 | 0.52 ms | 0.55 ms | 0.48 ms | 0.63 ms | 23.38 ms | 54.96 ms | 10.11 ms |
| **Total (4 Categorías)** | **13.70 ms** | 15.91 ms | **13.49 ms** | 15.10 ms | 15.33 ms | 123.42 ms | 250.14 ms | 1,085.66 ms |
| **Peak RSS (Cat 3 / Cat 4)** | **1.1 MB** 🏆 | 1.6 MB | 1.4 MB | 1.5 MB | 2.1 MB | 66.7 MB | 47.9 MB | 9.8 MB |
| **Tiempo de compilación** | **1.3–2.0 ms** 🏆 | 24–60 ms | 47–64 ms | 29–67 ms | 55–85 ms | 258–288 ms | — | — |
| **Tamaño binario (Cat 4)** | **1,203 B** 🏆 | 15,952 B | 15,992 B | 15,952 B | 4.5 MB | JVM | V8 | CPython |

Además, en **Criba de Eratóstenes (`100k × 30`, `out=9592`)**: **`punk 0.6.0` = 5.18 ms** frente a `gcc -O3` = 5.13 ms (**paridad 1.00×** gracias al análisis de positividad + BCE con paso variable + direccionamiento SIB directo `mov (%rbx,%r10,8)`).

---

## 🧠 ¿Por qué `punk`?

| | `punk 0.6.0` | C (`gcc`) | Rust (`rustc`) | Python |
| --- | :---: | :---: | :---: | :---: |
| **Sin dependencias externas (`0 LLVM`, `0 libc`, `0 GC`)** | ✅ | ❌ | ❌ | ❌ |
| **Compilador optimizador nativo de 4 fases** | ✅ | ✅ | ✅ | ❌ |
| **Binarios estáticos de ~1.2–10 KB** | ✅ | ⚠️ ~16 KB | ❌ ~4.5 MB | ❌ |
| **Seguridad de memoria (*ownership* + RAII + OOB)** | ✅ | ❌ | ✅ | ✅ *(GC)* |
| **Compilación en ~1.3–2.0 ms** | ✅ | ❌ | ❌ | — |

---

## 🛠️ Qué trae `punk 0.7.0`

- **Compilador optimizador nativo de 4 fases (x86-64 y ARM64) 100 % en `punk`**:
  - [`selfhost/ir.pnk`](selfhost/ir.pnk), [`opt.pnk`](selfhost/opt.pnk), [`regalloc.pnk`](selfhost/regalloc.pnk), [`ir_x86.pnk`](selfhost/ir_x86.pnk) y **`selfhost/ir_arm64.pnk`** (emisor nativo ELF64 AArch64 con `svc #0` y 0 `libc`).
  - **Inlining general por coste**, Constant Folding, CSE local, DCE en 3 pasadas, **TCO real (`jmp rel32` / `b rel26`, verificado a 500,000 niveles)**, LICM, análisis de positividad + BCE unitario/constante/paso-variable y auto-vectorización SSE2 de 128 bits.
- **Nuevas características del lenguaje y DX para IA**:
  - `if cond { a } else { b }` como expresión, rangos inclusivos `for i in start..=end`, buffers empaquetados de 1 byte **`ByteBuf`** (`buf_filled`, `buf_get`, `buf_set`, `buf_len` — **8× menos RAM** + BCE), `./punk check --json`, [`LLMS.txt`](LLMS.txt), servidor LSP 0-`libc` con `hover`/`completion` y extensión de VS Code en [`editors/vscode-punk/`](editors/vscode-punk/).
- **UEFI Bare-Metal avanzado (`--target=uefi`)**: runtime nativo [`selfhost/uefi_rt.pnk`](selfhost/uefi_rt.pnk) con disco FAT32 real (`EFI_SIMPLE_FILE_SYSTEM`), red Ethernet real (`EFI_SNP`), reloj RTC hardware y 128 KB de RAM plana para `punkOS 0.3`.

---

## 🌐 El Ecosistema `punk`

Cada proyecto vive en su propio repositorio bajo [**`punklang-dev`**](https://github.com/punklang-dev):

| Repositorio | Descripción |
|---|---|
| [**`punk`**](https://github.com/punklang-dev/punk) | Lenguaje base, compilador optimizador self-hosted de 4 fases y documentación en 9 capítulos |
| [**`punk-examples`**](https://github.com/punklang-dev/punk-examples) | DOOM 3D (34 KB), Breakout, Quicksort, Dijkstra, TCO/SIMD, servidor HTTP, X11 y ESP32 |
| [**`punkOS`**](https://github.com/punklang-dev/punkOS) | Sistema operativo gráfico UEFI x86-64 arrancable (`BOOTX64.EFI`) con 6 drivers nativos |
| [**`punkWeb`**](https://github.com/punklang-dev/punkWeb) | Navegador moderno (`punkWeb 2.1`) + motor web 100 % nativo sin `libc` (`punkWeb 1.0`) |

---

## 🔁 Punto fijo (*self-hosting*) y verificación

```bash
./verify.sh   # 21 suites + check --json + ARM64 + diferencial vs gcc -O3 + punto fijo stage2 == stage3
```

---

## 📄 Licencia

Licencia dual estilo Rust, a tu elección: **MIT** ([LICENSE-MIT](LICENSE-MIT)) o **Apache-2.0** ([LICENSE-APACHE](LICENSE-APACHE)).

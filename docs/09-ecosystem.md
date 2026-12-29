# 9. The punk Ecosystem

The `punk` project is intentionally split into **4 clean, focused repositories** under [`punklang-dev`](https://github.com/punklang-dev):

| Repository | Purpose | Highlights |
|---|---|---|
| [**`punk`**](https://github.com/punklang-dev/punk) | Core language & self-hosted compiler | `selfhost/punkc_boot.pnk`, `./punk`, `./punkc`, full `docs/`, `./verify.sh` (19 suites + fixed point). |
| [**`punk-examples`**](https://github.com/punklang-dev/punk-examples) | Games, algorithms, servers & tutorials | 3D `punk-DOOM`, `Breakout`, algorithms (Quicksort, Dijkstra, Matrix, Prime Sieve, RLE), HTTP server, X11 apps, ESP32/bare-metal. |
| [**`punkOS`**](https://github.com/punklang-dev/punkOS) | Bootable UEFI x86-64 Graphical OS | 61 KB `BOOTX64.EFI`, zero-flicker RAM double-buffering, 6 hardware drivers (`GPU`, `KBD`, `MOU`, `USB`, `DSK`, `NET`), QEMU & USB boot. |
| [**`punkWeb`**](https://github.com/punklang-dev/punkWeb) | 100% Native Zero-Dep Web Browser | 444 KB static binary: DNS + TLS 1.3 + HTML5 DOM + CSS Cascade + Flexbox/Tables + Native SVG/PNG/JPEG + Native JS + Multi-Tabs. |

---

## Contributing

Contributions are welcome across all 4 repositories!

1. Fork the repository you want to improve.
2. Make your changes and verify everything passes (`./verify.sh` in `punk`, or compile & run your `.pnk` program with `./punkc`).
3. Keep the core philosophy intact: **zero external dependencies, simple readable code, native speed**.
4. Open a Pull Request describing what you built or fixed.

## License

All `punklang-dev` projects are dual-licensed under **MIT OR Apache-2.0** (the same model as Rust).

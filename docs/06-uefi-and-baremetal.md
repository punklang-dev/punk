# 6. UEFI, Bare-Metal & Embedded Development

`punk` is designed from the ground up to run **without an operating system**. The same self-hosted compiler can emit:
- **Linux x86-64 ELF64** executables
- **UEFI x86-64 PE32+ (`BOOTX64.EFI`)** bootable operating system images
- **Bare-metal / embedded** targets (x86-64, ARM64, RISC-V / ESP32)

---

## Bootable UEFI Operating Systems (`punkOS`)

When targeting UEFI, `punkc` emits a valid **PE32+ Subsystem 10 (EFI Application)** binary directly — no `gnu-efi`, no `lld-link`, no `edk2`.

### UEFI & Hardware Builtins

| Builtin | Description |
|---|---|
| `uefi_init()` | Locate UEFI Graphics Output Protocol (GOP), allocate RAM backbuffer via `AllocatePages`, and initialize input protocols. |
| `uefi_present()` | Copy the entire RAM backbuffer to the linear GOP framebuffer via `rep movsq` (zero flicker). |
| `uefi_read_key()` | Poll UEFI `SimpleTextInput` for keystrokes. |
| `port_in8(port)` | Direct x86 `in al, dx` hardware I/O port read (used for PS/2 i8042 mouse/keyboard, PIC, CMOS, PCI). |
| `port_out8(port, val)` | Direct x86 `out dx, al` hardware I/O port write. |

### Zero-Flicker Double Buffering on Bare Metal

```text
  punkOS Kernel (RAM)                   Hardware Display (VRAM)
 ┌─────────────────────┐               ┌────────────────────────┐
 │  Backbuffer (RAM)   │  uefi_present │   GOP Framebuffer      │
 │  Draw desktop,      │ ────────────► │   (rep movsq burst)    │
 │  windows & cursor   │               │   Zero tearing/flicker │
 └─────────────────────┘               └────────────────────────┘
```

### Booting on QEMU or a Real USB Stick

See the dedicated [**punkOS**](https://github.com/punklang-dev/punkOS) repository for the complete bootable UEFI graphical desktop OS (`~61 KB` `BOOTX64.EFI`) with 6 native hardware drivers (`GPU`, `KBD`, `MOU`, `USB`, `DSK`, `NET`), QEMU launch script (`run_qemu.sh`), and real-PC USB flashing instructions.

---

## Bare-Metal & Embedded (`ESP32` / RISC-V / ARM64)

`punk` supports minimal bare-metal builds with zero runtime footprint. Check [`examples/baremetal.pnk`](https://github.com/punklang-dev/punk-examples) and [`examples/esp32_blink.pnk`](https://github.com/punklang-dev/punk-examples) for GPIO register-level programming examples.

---

## Next Steps

Continue to [Chapter 7: Compiler Architecture & Self-Hosting](07-compiler-architecture.md).

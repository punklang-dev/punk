# 5. Systems Programming, Linux Syscalls & Networking

Because `punk` has **zero `libc`**, every OS interaction compiles straight to native Linux x86-64 `syscall` instructions.

---

## Command-Line Arguments

```punk
fn main() -> i64 {
    let n = argc()
    println("Arguments received: {}", n)
    return 0
}
```

Use `argc()` to check argument count and `argv_get(index, &mut out_buf)` to read command-line arguments into a byte vector.

---

## File & Socket I/O Builtins

| Builtin | Linux Syscall | Description |
|---|---|---|
| `sys_read_byte(fd)` | `SYS_read` (0) | Blocking single-byte read from file descriptor (`-1` on EOF/error). |
| `sys_write_byte(fd, b)` | `SYS_write` (1) | Write a single byte to file descriptor. |
| `sys_close(fd)` | `SYS_close` (3) | Close a file or socket descriptor. |
| `sys_getrandom(&mut buf, len)` | `SYS_getrandom` (318) | Fill `buf` with cryptographically secure random bytes from the Linux kernel. |

### Zero-CPU Blocking Event Loops

When writing GUI apps (like `punkWeb`) or servers, calling `sys_read_byte(fd)` puts the process to sleep inside the Linux kernel until the X11 server or remote peer sends a packet — resulting in **0.0% CPU usage at idle** with zero fan spin.

---

## Pure-Syscall Networking

`punk` provides direct kernel socket primitives with **no OpenSSL, no `libcurl`, no `libc`**:

| Builtin | Description |
|---|---|
| `net_tcp_connect(ip_le, port)` | Open a blocking IPv4 TCP socket to `ip_le` (little-endian packed IPv4) on `port`. Returns `fd` or `< 0`. |
| `net_udp_exchange(ip_le, port, &req, &mut resp)` | Send a UDP datagram (`req`) and receive the reply into `resp`. Used for RFC 1035 DNS resolution. |

### Example: Packing an IPv4 Address (`1.1.1.1`)

```punk
fn pack_ip(a: i64, b: i64, c: i64, d: i64) -> i64 {
    return (a & 255) | ((b & 255) << 8) | ((c & 255) << 16) | ((d & 255) << 24)
}
```

Using only `net_udp_exchange`, `net_tcp_connect`, `sys_getrandom`, `sys_read_byte`, and `sys_write_byte`, [`punkWeb`](https://github.com/punklang-dev/punkWeb) implements a complete **DNS RFC 1035 + TLS 1.3 (X25519 + ChaCha20-Poly1305 + SHA-256/HKDF) + HTTP/1.1** client in pure `punk`.

---

## Native X11 Graphics (0 `libX11`)

`punk` applications talk directly to the X11 server over the Unix domain socket `/tmp/.X11-unix/X0` using raw X11 wire protocol messages and fast RAM-to-Pixmap blitting:

| Builtin | Description |
|---|---|
| `x11_blit_wh(fd, drw, gc, &fb, w, h)` | Atomically blit an arbitrary `w × h` ARGB RAM framebuffer to an X11 Pixmap in 16-row bands (supports dynamic resizing up to 4K). |
| `x11_blit_2x(fd, drw, gc, &fb)` | High-speed 2× upscaled blit used by 60fps games like `punk-DOOM`. |

Double-buffering pattern (zero flicker):
1. Render the entire frame into a RAM `VecI64` framebuffer (`fb`).
2. Blit `fb` to an offscreen X11 `Pixmap` using `x11_blit_wh`.
3. Issue a single X11 `CopyArea` request from `Pixmap` → `Window`.

---

## Next Steps

Continue to [Chapter 6: UEFI, Bare-Metal & Embedded](06-uefi-and-baremetal.md).

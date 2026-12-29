# 8. Benchmarks, Performance Tips & Current Quirks

---

## Real Benchmarks

`punk` compiles directly to tight x86-64 machine code with zero GC pauses and zero runtime overhead.

### Binary Size & Dependencies

| Application | Binary Size | Dynamic Libs (`ldd`) |
|---|---|---|
| `hello.pnk` | **1.4 KB** | `not a dynamic executable` (0) |
| `breakout.pnk` (60fps X11 game) | **9.8 KB** | `not a dynamic executable` (0) |
| `doom.pnk` (60fps 3D raycaster) | **34.4 KB** | `not a dynamic executable` (0) |
| `punkOS` (`BOOTX64.EFI` UEFI OS) | **61 KB** | Bare-metal PE32+ (0) |
| `punkWeb 1.0` (TLS 1.3 + DOM + CSS + Flex + SVG + PNG + JPEG + JS) | **444 KB** | `not a dynamic executable` (0) |

### Differential Verification Against `gcc -O3`

`./verify.sh` runs an automated differential test comparing identical numerical workloads compiled by `punk` vs `gcc -O3`, verifying exact mathematical equality (`80148 == 80148`) and native execution speed.

---

## Performance Best Practices

1. **Use Structure-of-Arrays (SoA)** for large datasets (DOM trees, game entities, pixel buffers) to maximize L1/L2 cache hit rates.
2. **Pre-allocate large buffers once** (`let mut fb = vec_filled(3686400, 0)`) and reuse them across frames instead of allocating per frame.
3. **Reuse scratch vectors** with `vec_clear(&mut tmp)` inside hot loops.
4. **Block on I/O** (`sys_read_byte(fd)`) in event loops instead of busy-polling — achieves **0.0% CPU** at idle.

---

## Current Alpha Syntax Rules (Good to Know)

`punk` is currently in **0.5.0 Alpha**. Keeping these four compiler rules in mind will save you time:

1. **`if` is a statement, not an expression:**
   ```punk
   // Do this:
   let mut color = 0
   if dark == 1 { color = 1 } else { color = 2 }
   ```
2. **Use `while` for non-zero starts or expression bounds:**
   `for i in 0..n` expects a literal `0` start and a simple variable/literal `n`. For `start..end` or `0..(a + b)`, use `while`:
   ```punk
   let mut i = start
   while i < a + b {
       // ...
       i += 1
   }
   ```
3. **`vec_filled(n, val)` is for `let` declarations:**
   To reset an existing vector, use `vec_clear(&mut v)` and push new values.
4. **Array element updates use explicit assignment:**
   Write `arr[i] = arr[i] + 1` rather than `arr[i] += 1`.

---

## Next Steps

Continue to [Chapter 9: The punk Ecosystem](09-ecosystem.md).

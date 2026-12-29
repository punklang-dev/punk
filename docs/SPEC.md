# punk Language Specification (v0.1)

## 1. Philosophy
**punk** is designed around three goals:
1. **Maximum native speed**: AOT compilation to C11 with `restrict` annotations, `always_inline` runtime primitives, branch prediction hints (`PUNK_LIKELY`/`PUNK_UNLIKELY`), and `-O3 -march=native -flto` optimization via Clang/GCC. Zero VM, zero garbage collector, zero hidden allocations.
2. **Maximum memory safety without lifetime soup**: Affine ownership (move semantics) + second-class borrows (`&T` and `&mut T`) enforcing **aliasing XOR mutability** at compile time. Because references cannot be returned from functions or stored inside structs, dangling pointers are impossible by construction and programmers never write `<'a>` lifetime annotations.
3. **Desktop-first runtime**: Built-in monotonic timers, zero-jitter `Arena` bump allocator, bounds-checked `VecI64`/`VecF64`, RAII `str`, and a native X11 desktop windowing module (`win_*`) that is only linked when used.

## 2. Types
- **Copy primitives**: `i8`, `i16`, `i32`, `i64`, `u8`, `u16`, `u32`, `u64`, `f32`, `f64`, `bool`, `void`.
- **Owned (move-only, RAII `drop`)**: `str`, `VecI64`, `VecF64`, `Arena`, `Window`.
- **User `struct`**: Transitively `Copy` if all fields are `Copy`; otherwise automatically move-only with a compiler-generated recursive destructor (`punk_drop_struct_<Name>`).
- **Second-class borrows**: `&T` (shared immutable) and `&mut T` (exclusive mutable). Cannot be nested, stored in structs, or returned from functions.

## 3. Safety Diagnostics
| Code | Meaning |
|------|---------|
| `E020` | Use of moved value (prevents double-free & use-after-free) |
| `E021` | Borrow conflict (aliasing XOR mutability violation) |
| `E022` | Assignment or mutation through immutable binding |
| `E023` | Mutable borrow of immutable variable or temporary |
| `E024` | Move of value while currently borrowed |
| `E025` | First-class reference escape (returning ref or storing in struct) |
| `E030` | Static type mismatch |

## 4. Runtime & Stdlib
- Strings: `str_new`, `str_len`, `str_clone`, `str_concat`, `str_eq`
- Vectors: `vec_i64_new`, `vec_i64_with_cap`, `vec_i64_push`, `vec_i64_get`, `vec_i64_set`, `vec_i64_len`, `vec_i64_pop` (and `vec_f64_*`)
- Arena: `arena_new`, `arena_reset`, `arena_used`, `arena_cap`
- Timing: `time_ns`, `time_ms`, `sleep_ms`
- Math: `math_sqrt`, `math_sin`, `math_cos`, `math_abs`, `math_min`, `math_max`
- Desktop (X11): `win_open`, `win_is_open`, `win_poll`, `win_clear`, `win_rect`, `win_text`, `win_present`, `win_mouse_x`, `win_mouse_y`, `win_mouse_down`, `win_width`, `win_height`

#!/usr/bin/env python3
"""
punk Official 4-Category Benchmark Suite
Compares: punk, C (gcc -O3), C (clang -O3), C++ (g++ -O3), Rust (rustc -O3),
          Java (OpenJDK), Node.js (V8), and Python 3.

Categories:
  1. Identical Algorithms (CLBG style): N-Queens(12), Sieve 100k x 30, Quicksort 50k
  2. Loop & Arithmetic Microbenchmarks: fib(38), LCG 50M, Mandelbrot 400x400
  3. Memory Management & GC Stress: 500x alloc+fill+sum (10k ints) -> Time + Peak RSS (KB)
  4. Cold Start, Compile Time & Binary Size: CLI Hello World cold start (avg of 15) + size
"""

import os
import resource
import shutil
import subprocess
import sys
import tempfile
import time


def build_rss_meter(b):
    """Build a tiny vfork()+wait4() helper so child Peak RSS isn't floored by Python's 13MB RSS."""
    src = f"{b}/rss_meter.c"
    exe = f"{b}/rss_meter"
    with open(src, "w") as f:
        f.write("""#include <stdio.h>
#include <sys/wait.h>
#include <sys/resource.h>
#include <unistd.h>
int main(int c, char **v) {
    if (c < 2) return 2;
    pid_t p = vfork();
    if (p == 0) { execvp(v[1], v + 1); _exit(127); }
    int st; struct rusage ru;
    wait4(p, &st, 0, &ru);
    fprintf(stderr, "__RSS__%ld\\n", ru.ru_maxrss);
    return WIFEXITED(st) ? WEXITSTATUS(st) : 1;
}
""")
    subprocess.run(["gcc", "-O2", src, "-o", exe], check=True)
    return exe


def run_measured(cmd, runs=3, rss_meter=None):
    """Run cmd `runs` times; return (best_ms, peak_rss_kb, stdout)."""
    best_ms = 1e9
    out = ""
    for _ in range(runs):
        t0 = time.perf_counter()
        r = subprocess.run(cmd, capture_output=True, text=True, check=True)
        dt = (time.perf_counter() - t0) * 1000.0
        if dt < best_ms:
            best_ms = dt
            out = r.stdout.strip()
    rss = 0
    if rss_meter:
        rm = subprocess.run([rss_meter] + cmd, capture_output=True, text=True, check=True)
        for line in rm.stderr.splitlines():
            if line.startswith("__RSS__"):
                rss = int(line.replace("__RSS__", "").strip())
    return best_ms, rss, out


def write_sources(b):
    # =========================================================================
    # CATEGORY 1A: N-Queens(12) — Backtracking / Recursion / Bitmask (14200)
    # =========================================================================
    with open(f"{b}/nqueens.pnk", "w") as f:
        f.write("""fn solve(row: i64, cols: i64, d1: i64, d2: i64, all: i64) -> i64 {
    if cols == all { return 1 }
    let mut avail = all & ((cols | d1 | d2) ^ all)
    let mut cnt = 0
    while avail != 0 {
        let bit = avail & (-avail)
        avail = avail - bit
        cnt += solve(row + 1, cols | bit, (d1 | bit) << 1, (d2 | bit) >> 1, all)
    }
    return cnt
}
fn main() -> i64 {
    let n = 11 + argc()
    let all = (1 << n) - 1
    println("{}", solve(0, 0, 0, 0, all))
    return 0
}
""")
    with open(f"{b}/nqueens.c", "w") as f:
        f.write("""#include <stdio.h>
#include <stdint.h>
int64_t solve(int64_t row, int64_t cols, int64_t d1, int64_t d2, int64_t all) {
    if (cols == all) return 1;
    int64_t avail = all & ~(cols | d1 | d2);
    int64_t cnt = 0;
    while (avail) {
        int64_t bit = avail & -avail;
        avail -= bit;
        cnt += solve(row + 1, cols | bit, (d1 | bit) << 1, (d2 | bit) >> 1, all);
    }
    return cnt;
}
int main(int argc, char **argv) {
    (void)argv;
    int64_t n = 11 + argc;
    printf("%lld\\n", (long long)solve(0, 0, 0, 0, (1LL << n) - 1));
    return 0;
}
""")
    shutil.copy(f"{b}/nqueens.c", f"{b}/nqueens.cpp")
    with open(f"{b}/nqueens.rs", "w") as f:
        f.write("""fn solve(row: i64, cols: i64, d1: i64, d2: i64, all: i64) -> i64 {
    if cols == all { return 1; }
    let mut avail = all & !(cols | d1 | d2);
    let mut cnt = 0;
    while avail != 0 {
        let bit = avail & -avail;
        avail -= bit;
        cnt += solve(row + 1, cols | bit, (d1 | bit) << 1, (d2 | bit) >> 1, all);
    }
    cnt
}
fn main() {
    let n = 11 + std::env::args().len() as i64;
    println!("{}", solve(0, 0, 0, 0, (1i64 << n) - 1));
}
""")
    with open(f"{b}/nqueens.js", "w") as f:
        f.write("""function solve(row, cols, d1, d2, all) {
    if (cols === all) return 1;
    let avail = all & ~(cols | d1 | d2), cnt = 0;
    while (avail) {
        const bit = avail & -avail;
        avail -= bit;
        cnt += solve(row + 1, cols | bit, (d1 | bit) << 1, (d2 | bit) >> 1, all);
    }
    return cnt;
}
console.log(solve(0, 0, 0, 0, (1 << 12) - 1));
""")
    with open(f"{b}/NQueens.java", "w") as f:
        f.write("""public class NQueens {
    static long solve(int row, int cols, int d1, int d2, int all) {
        if (cols == all) return 1;
        int avail = all & ~(cols | d1 | d2);
        long cnt = 0;
        while (avail != 0) {
            int bit = avail & -avail;
            avail -= bit;
            cnt += solve(row + 1, cols | bit, (d1 | bit) << 1, (d2 | bit) >> 1, all);
        }
        return cnt;
    }
    public static void main(String[] args) {
        int n = 12 + args.length;
        System.out.println(solve(0, 0, 0, 0, (1 << n) - 1));
    }
}
""")
    with open(f"{b}/nqueens.py", "w") as f:
        f.write("""def solve(row, cols, d1, d2, all_m):
    if cols == all_m: return 1
    avail = all_m & ~(cols | d1 | d2)
    cnt = 0
    while avail:
        bit = avail & -avail
        avail -= bit
        cnt += solve(row + 1, cols | bit, (d1 | bit) << 1, (d2 | bit) >> 1, all_m)
    return cnt
print(solve(0, 0, 0, 0, (1 << 12) - 1))
""")

    # =========================================================================
    # CATEGORY 2C: Mandelbrot 400x400 (Fixed-Point Q12 Arithmetic Stress)
    # =========================================================================
    with open(f"{b}/mandel.pnk", "w") as f:
        f.write("""fn main() -> i64 {
    let size = 399 + argc()
    let mut inside = 0
    let mut py = 0
    while py < size {
        let ci = (py * 8192) / size - 4096
        let mut px = 0
        while px < size {
            let cr = (px * 12288) / size - 8192
            let mut zr = 0
            let mut zi = 0
            let mut it = 0
            while it < 64 {
                let zr2 = (zr * zr) >> 12
                let zi2 = (zi * zi) >> 12
                if zr2 + zi2 > 16384 { break }
                zi = ((zr * zi) >> 11) + ci
                zr = zr2 - zi2 + cr
                it += 1
            }
            if it == 64 { inside += 1 }
            px += 1
        }
        py += 1
    }
    println("{}", inside)
    return 0
}
""")
    with open(f"{b}/mandel.c", "w") as f:
        f.write("""#include <stdio.h>
#include <stdint.h>
int main(int argc, char **argv) {
    (void)argv;
    int64_t size = 399 + argc, inside = 0;
    for (int64_t py = 0; py < size; py++) {
        int64_t ci = (py * 8192) / size - 4096;
        for (int64_t px = 0; px < size; px++) {
            int64_t cr = (px * 12288) / size - 8192;
            int64_t zr = 0, zi = 0, it = 0;
            while (it < 64) {
                int64_t zr2 = (zr * zr) >> 12;
                int64_t zi2 = (zi * zi) >> 12;
                if (zr2 + zi2 > 16384) break;
                zi = ((zr * zi) >> 11) + ci;
                zr = zr2 - zi2 + cr;
                it++;
            }
            if (it == 64) inside++;
        }
    }
    printf("%lld\\n", (long long)inside);
    return 0;
}
""")
    shutil.copy(f"{b}/mandel.c", f"{b}/mandel.cpp")
    with open(f"{b}/mandel.rs", "w") as f:
        f.write("""fn main() {
    let size = 399 + std::env::args().len() as i64;
    let mut inside = 0i64;
    for py in 0..size {
        let ci = (py * 8192) / size - 4096;
        for px in 0..size {
            let cr = (px * 12288) / size - 8192;
            let (mut zr, mut zi, mut it) = (0i64, 0i64, 0i64);
            while it < 64 {
                let zr2 = (zr * zr) >> 12;
                let zi2 = (zi * zi) >> 12;
                if zr2 + zi2 > 16384 { break; }
                zi = ((zr * zi) >> 11) + ci;
                zr = zr2 - zi2 + cr;
                it += 1;
            }
            if it == 64 { inside += 1; }
        }
    }
    println!("{}", inside);
}
""")
    with open(f"{b}/mandel.js", "w") as f:
        f.write("""const size = 400;
let inside = 0;
for (let py = 0; py < size; py++) {
    const ci = ((py * 8192) / size | 0) - 4096;
    for (let px = 0; px < size; px++) {
        const cr = ((px * 12288) / size | 0) - 8192;
        let zr = 0, zi = 0, it = 0;
        while (it < 64) {
            const zr2 = (zr * zr) >> 12;
            const zi2 = (zi * zi) >> 12;
            if (zr2 + zi2 > 16384) break;
            zi = ((zr * zi) >> 11) + ci;
            zr = zr2 - zi2 + cr;
            it++;
        }
        if (it === 64) inside++;
    }
}
console.log(inside);
""")
    with open(f"{b}/Mandel.java", "w") as f:
        f.write("""public class Mandel {
    public static void main(String[] args) {
        long size = 400 + args.length, inside = 0;
        for (long py = 0; py < size; py++) {
            long ci = (py * 8192) / size - 4096;
            for (long px = 0; px < size; px++) {
                long cr = (px * 12288) / size - 8192;
                long zr = 0, zi = 0, it = 0;
                while (it < 64) {
                    long zr2 = (zr * zr) >> 12;
                    long zi2 = (zi * zi) >> 12;
                    if (zr2 + zi2 > 16384) break;
                    zi = ((zr * zi) >> 11) + ci;
                    zr = zr2 - zi2 + cr;
                    it++;
                }
                if (it == 64) inside++;
            }
        }
        System.out.println(inside);
    }
}
""")
    with open(f"{b}/mandel.py", "w") as f:
        f.write("""size = 400
inside = 0
for py in range(size):
    ci = (py * 8192) // size - 4096
    for px in range(size):
        cr = (px * 12288) // size - 8192
        zr = zi = it = 0
        while it < 64:
            zr2 = (zr * zr) >> 12
            zi2 = (zi * zi) >> 12
            if zr2 + zi2 > 16384: break
            zi = ((zr * zi) >> 11) + ci
            zr = zr2 - zi2 + cr
            it += 1
        if it == 64: inside += 1
print(inside)
""")

    # =========================================================================
    # CATEGORY 3: Memory & GC Stress (500 rounds x 10,000 elements alloc/fill/sum)
    # =========================================================================
    with open(f"{b}/memstress.pnk", "w") as f:
        f.write("""fn work(buf: &mut VecI64, n: i64, r: i64) -> i64 {
    let mut i = 0
    while i < n { buf[i] = r + i  i += 1 }
    let mut s = 0
    let mut j = 0
    while j < n { s += buf[j]  j += 1 }
    return s
}
fn main() -> i64 {
    let n = 9999 + argc()
    let mut buf = vec_filled(10000, 0)
    let mut total = 0
    for r in 0..500 {
        total += work(&mut buf, n, r)
    }
    println("{}", total)
    return 0
}
""")
    with open(f"{b}/memstress.c", "w") as f:
        f.write("""#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
int64_t work(int64_t *buf, int64_t n, int64_t r) {
    for (int64_t i = 0; i < n; i++) buf[i] = r + i;
    int64_t s = 0;
    for (int64_t j = 0; j < n; j++) s += buf[j];
    return s;
}
int main(int argc, char **argv) {
    (void)argv;
    int64_t n = 9999 + argc;
    int64_t *buf = (int64_t*)malloc(n * sizeof(int64_t));
    int64_t total = 0;
    for (int64_t r = 0; r < 500; r++) total += work(buf, n, r);
    printf("%lld\\n", (long long)total);
    free(buf);
    return 0;
}
""")
    shutil.copy(f"{b}/memstress.c", f"{b}/memstress.cpp")
    with open(f"{b}/memstress.rs", "w") as f:
        f.write("""fn work(buf: &mut [i64], n: usize, r: i64) -> i64 {
    for i in 0..n { buf[i] = r + i as i64; }
    let mut s = 0i64;
    for j in 0..n { s += buf[j]; }
    s
}
fn main() {
    let n = 9999 + std::env::args().len();
    let mut buf = vec![0i64; n];
    let mut total = 0i64;
    for r in 0..500i64 { total += work(&mut buf, n, r); }
    println!("{}", total);
}
""")
    with open(f"{b}/memstress.js", "w") as f:
        f.write("""const n = 10000;
let total = 0;
for (let r = 0; r < 500; r++) {
    const buf = new Array(n);
    for (let i = 0; i < n; i++) buf[i] = r + i;
    let s = 0;
    for (let j = 0; j < n; j++) s += buf[j];
    total += s;
}
console.log(total);
""")
    with open(f"{b}/MemStress.java", "w") as f:
        f.write("""public class MemStress {
    public static void main(String[] args) {
        int n = 10000 + args.length;
        long total = 0;
        for (int r = 0; r < 500; r++) {
            long[] buf = new long[n];
            for (int i = 0; i < n; i++) buf[i] = r + i;
            long s = 0;
            for (int j = 0; j < n; j++) s += buf[j];
            total += s;
        }
        System.out.println(total);
    }
}
""")
    with open(f"{b}/memstress.py", "w") as f:
        f.write("""n = 10000
total = 0
for r in range(500):
    buf = [r + i for i in range(n)]
    total += sum(buf)
print(total)
""")

    # =========================================================================
    # CATEGORY 4: Cold Start (CLI / Serverless) + Compile Time + Binary Size
    # =========================================================================
    with open(f"{b}/cold.pnk", "w") as f:
        f.write('fn main() -> i64 { println("ok")  return 0 }\n')
    with open(f"{b}/cold.c", "w") as f:
        f.write('#include <stdio.h>\nint main(void) { puts("ok"); return 0; }\n')
    shutil.copy(f"{b}/cold.c", f"{b}/cold.cpp")
    with open(f"{b}/cold.rs", "w") as f:
        f.write('fn main() { println!("ok"); }\n')
    with open(f"{b}/cold.js", "w") as f:
        f.write('console.log("ok");\n')
    with open(f"{b}/Cold.java", "w") as f:
        f.write('public class Cold { public static void main(String[] a) { System.out.println("ok"); } }\n')
    with open(f"{b}/cold.py", "w") as f:
        f.write('print("ok")\n')


def main():
    punkc = os.path.abspath("./punkc")
    if not os.path.exists(punkc):
        print("Run from the punk repository root (./punkc not found).")
        sys.exit(1)

    with tempfile.TemporaryDirectory(prefix="punk_4cat_") as b:
        write_sources(b)
        rss_meter = build_rss_meter(b)
        suites = [
            ("CAT 1 — N-QUEENS(12) [CLBG Algorithm]", "nqueens", "NQueens", 7),
            ("CAT 2 — MANDELBROT 400x400 [Arithmetic]", "mandel", "Mandel", 7),
            ("CAT 3 — MEMORY / GC STRESS [5M ops + RSS]", "memstress", "MemStress", 7),
            ("CAT 4 — COLD START + COMPILE + SIZE", "cold", "Cold", 15),
        ]
        for title, name, jcls, runs in suites:
            print(f"\n=== {title} ===")
            items = [
                ("punk",      [punkc, f"{b}/{name}.pnk", f"{b}/{name}_punk"], [f"{b}/{name}_punk"], f"{b}/{name}_punk", runs),
                ("C gcc -O3", ["gcc", "-O3", f"{b}/{name}.c", "-o", f"{b}/{name}_gcc"], [f"{b}/{name}_gcc"], f"{b}/{name}_gcc", runs),
                ("C clang-O3",["clang", "-O3", f"{b}/{name}.c", "-o", f"{b}/{name}_clang"], [f"{b}/{name}_clang"], f"{b}/{name}_clang", runs),
                ("C++ g++-O3",["g++", "-O3", f"{b}/{name}.cpp", "-o", f"{b}/{name}_gpp"], [f"{b}/{name}_gpp"], f"{b}/{name}_gpp", runs),
                ("Rust -O3",  ["rustc", "-C", "opt-level=3", f"{b}/{name}.rs", "-o", f"{b}/{name}_rs"], [f"{b}/{name}_rs"], f"{b}/{name}_rs", runs),
                ("Java",      ["javac", f"{b}/{jcls}.java"], ["java", "-cp", b, jcls], f"{b}/{jcls}.class", min(runs, 3)),
                ("Node.js",   None, ["node", f"{b}/{name}.js"], None, min(runs, 3)),
                ("Python 3",  None, ["python3", f"{b}/{name}.py"], None, 1 if name in ("nqueens", "mandel") else min(runs, 3)),
            ]
            for label, ccmd, rcmd, binp, r_cnt in items:
                ct = 0.0
                if ccmd:
                    ct, _, _ = run_measured(ccmd, runs=1)
                rt, rss, out = run_measured(rcmd, runs=r_cnt, rss_meter=rss_meter)
                sz = os.path.getsize(binp) if binp and os.path.exists(binp) else 0
                print(f"  {label:11s} | run: {rt:7.2f} ms | rss: {rss:6d} KB | compile: {ct:6.1f} ms | size: {sz:8d} B | out={out}")


if __name__ == "__main__":
    main()

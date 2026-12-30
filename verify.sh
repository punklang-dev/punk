#!/usr/bin/env bash
set -euo pipefail

echo "=== punk Master Verification Suite (100% self-hosted) ==="
./punk examples/verify_all.pnk
./punk examples/hola.pnk
./punk examples/bench_loop.pnk
./punk examples/bench_fib.pnk
./punk selfhost/punk_ssa.pnk
./punk selfhost/punk_safety.pnk
./punk selfhost/punk_targets.pnk
./punk selfhost/punk_formats.pnk
./punk selfhost/punk_fmt.pnk
./punk selfhost/punk_bench.pnk
./punk selfhost/punk_arena.pnk
./punk selfhost/punk_typesys.pnk
./punk selfhost/punk_debug.pnk
./punk selfhost/punk_json.pnk
./punk selfhost/punk_fpu.pnk
./punk selfhost/punk_lsp.pnk | python3 -m json.tool > /dev/null
./punk selfhost/punk_fuzz.pnk
./punk selfhost/punk_core_check.pnk
./punk selfhost/punk_ext.pnk
./punk selfhost/punk_ir_verify.pnk
./punk selfhost/punk_07_verify.pnk
./punk check selfhost/punk_ir_verify.pnk
./punk check --json selfhost/punk_07_verify.pnk | python3 -m json.tool > /dev/null
./punk --target=arm64 examples/bench_fib.pnk /tmp/punk_arm64_chk
file /tmp/punk_arm64_chk | grep -q "ARM aarch64"
rm -f /tmp/punk_arm64_chk
./examples/diff_test.sh

# Fixed-point self-hosting verification
./punk selfhost/punkc_boot.pnk /tmp/punkc_fp
cmp ./punkc /tmp/punkc_fp
rm -f /tmp/punkc_fp /tmp/rv32 /tmp/a64b /tmp/wasm /tmp/pe32 /tmp/maco /tmp/uf2b /tmp/thmb /tmp/fz1 /tmp/t65 /tmp/fpu

echo ""
echo "=== ALL 21 SUITES + CHECK --JSON + ARM64 + DIFFERENTIAL TEST + FIXED POINT PASSED! ==="

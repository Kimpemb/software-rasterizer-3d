#!/usr/bin/env bash
# Software-Rasterizer/verify_all.sh
# End-to-end check: runs every phase demo and reports PASS/FAIL.
# Usage (from the project root, in Git Bash):  bash verify_all.sh

fail=0

check() {
  local label="$1" marker="$2"
  shift 2
  local out
  out="$("$@" 2>&1)"
  if echo "$out" | grep -q "$marker"; then
    echo "PASS  $label"
  else
    echo "FAIL  $label"
    echo "$out" | tail -8
    fail=1
  fi
}

echo "Running all checks (about 2-3 minutes)..."
check "Phase 1: Z-buffer self-test"            "covered pixels"            python rasterizer.py
check "Phase 1: Suzanne render"                "PHASE 1 OK"                python main.py
check "Phase 2: shading, culling, clipping"    "PHASE 2 OK"                python render_phase2.py
check "Phase 3: affine vs perspective-correct" "PHASE 3 CHECKERBOARD OK"   python checkerboard_demo.py
check "Phase 3: benchmark"                     "PHASE 3 BENCHMARK OK"      python benchmark.py
check "Phase 4: final render + turntable"      "PHASE 4 OK"                python render_final.py

echo
if [ "$fail" -eq 0 ]; then
  echo "ALL CHECKS PASSED"
else
  echo "SOME CHECKS FAILED"
  exit 1
fi

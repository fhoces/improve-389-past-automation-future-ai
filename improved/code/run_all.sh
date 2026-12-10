#!/bin/bash
# Rerun the whole chain: BLS benchmarks, Figure 4 read, data gate, accounting,
# checks against the paper, diagnostics, and the made-up-data test.
# Usage: bash run_all.sh WORK_DIR PAPER_PDF [PYTHON]
#   WORK_DIR holds inputs/ (the two BLS workbooks) and gets inputs/*.csv and out/.
#   PAPER_PDF is the paper, Version 1.0 (Figure 4 is on PDF page 28).
set -euo pipefail
W="$1"; PDF="$2"; PY="${3:-python3}"
mkdir -p "$W/out"
C="$(cd "$(dirname "$0")" && pwd)"
"$PY" -I "$C/prepare_bls.py" "$W/inputs" \
  "$W/inputs/total-factor-productivity-major-sectors-historical.xlsx" \
  "$W/inputs/total-factor-productivity-major-sectors.xlsx"
"$PY" -I "$C/read_figure4.py" "$PDF" "$W/inputs/x_figure4.csv" --check-out "$W/out/figure4_check.txt"
"$PY" -I "$C/data_gate.py" "$W/inputs" "$W/out"
"$PY" -I "$C/accounting.py" "$W/inputs/bls_pb_benchmarks.csv" "$W/inputs/x_figure4.csv" "$W/out"
"$PY" -I "$C/compare.py" "$W/out"
"$PY" -I "$C/diagnostics.py" "$W/inputs" "$W/out"
"$PY" -I "$C/test_accounting.py"

"""Data gate (plan action 5): hold the BLS benchmarks to the paper's printed
values before any automation step.

Paper values (Jones and Tonetti, Version 1.0 and its Online Appendix):
  capital shares 1950, 1975, 2000, 2023: 34.7, 33.1, 32.8, 42.0 percent (Table J.1, page A-41)
  TFP growth 1950-2023 by endpoints: 1.16 percent (page A-18); 1.2 (Table 2)
  output per unit of labor input growth: 1.9 percent (page A-38)
  whole-period average capital share: 0.347 (page A-18)
Stop S3 if a capital share misses by more than 1 percentage point or TFP growth
by more than 0.05.

Usage:
    python3 data_gate.py INPUTS_DIR OUT_DIR
Reads INPUTS_DIR/bls_pb_benchmarks.csv and bls_pb_labor_share_candidates.csv.
Writes OUT_DIR/data_gate.txt. Exit status 3 if the gate fails for the BLS share.
"""
import math
import os
import sys

import pandas as pd

J1 = {1950: 0.347, 1975: 0.331, 2000: 0.328, 2023: 0.420}
TFP_PAPER, TFP_TOL = 1.16, 0.05
YL_PAPER = 1.9
SK_BAR_PAPER = 0.347
SK_TOL = 0.01


def gate(bench, s_l, label, lines):
    years = sorted(bench.index)
    T = years[-1] - years[0]
    ok = True
    lines.append(f"Labor share candidate: {label}")
    for y in years:
        sk = 1 - s_l[y]
        miss = abs(sk - J1[y])
        flag = "pass" if miss <= SK_TOL else "FAIL"
        ok &= miss <= SK_TOL
        lines.append(f"  s_K {y}: ours {100 * sk:.2f}, paper {100 * J1[y]:.1f} (Table J.1, page A-41), "
                     f"gap {100 * (sk - J1[y]):+.2f} pp: {flag}")
    sks = [1 - s_l[y] for y in years]
    bar = sum((t1 - t0) * (a + b) / 2 for t0, t1, a, b in
              zip(years[:-1], years[1:], sks[:-1], sks[1:])) / T
    lines.append(f"  s_K whole-period (duration-weighted interval means): ours {bar:.4f}, "
                 f"paper {SK_BAR_PAPER} (page A-18), gap {bar - SK_BAR_PAPER:+.4f}")
    return ok


def main():
    inp, out = sys.argv[1], sys.argv[2]
    bench = pd.read_csv(os.path.join(inp, "bls_pb_benchmarks.csv")).set_index("year")
    cand = pd.read_csv(os.path.join(inp, "bls_pb_labor_share_candidates.csv")).set_index("year")
    years = sorted(bench.index)
    T = years[-1] - years[0]
    lines = [f"Data gate (plan action 5), benchmark years {years}"]
    g_tfp = 100 * math.log(bench.loc[years[-1], "TFP"] / bench.loc[years[0], "TFP"]) / T
    tfp_ok = abs(g_tfp - TFP_PAPER) <= TFP_TOL
    lines.append(f"TFP growth {years[0]}-{years[-1]} by endpoints: ours {g_tfp:.4f}, paper {TFP_PAPER} "
                 f"(page A-18) and 1.2 (Table 2), gap {g_tfp - TFP_PAPER:+.4f}: "
                 + ("pass" if tfp_ok else "FAIL"))
    yl = bench["Y"] / bench["L"]
    g_yl = 100 * math.log(yl[years[-1]] / yl[years[0]]) / T
    lines.append(f"Output per unit of labor input growth: ours {g_yl:.4f}, paper {YL_PAPER} (page A-38), "
                 f"gap {g_yl - YL_PAPER:+.4f} (rounds to {g_yl:.1f})")
    results = {}
    for col, label in [("s_L", "BLS labor share series (compensation over combined input costs, 3 decimals)"),
                       ("s_L_comp_over_costs", "labor compensation / (labor compensation + capital costs), full precision"),
                       ("s_L_comp_over_va", "labor compensation / current-dollar value-added output")]:
        results[col] = gate(bench, cand[col], label, lines)
    main_ok = tfp_ok and results["s_L"]
    lines.append("Verdict for the BLS labor share series: " + ("PASS" if main_ok else "FAIL (Stop S3)"))
    for col, ok in results.items():
        lines.append(f"  capital-share gate with {col}: " + ("pass" if ok else "fail"))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "data_gate.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    sys.exit(0 if main_ok else 3)


if __name__ == "__main__":
    main()

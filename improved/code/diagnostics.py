"""Diagnostics (plan action 11), recorded and never used as the match.

  base        the main run (BLS labor share series, Figure 4 interval rates)
  a_xconst    x = 2.00 in every interval (Table 4 mean)
  b1_skJ1     capital shares in sK_n from Table J.1 (page A-41); g_sL still from BLS
  b2_shareJ1  labor share = 1 - Table J.1 capital share everywhere (g_sL and sK_n):
              isolates the effect of the BLS vintage on the shares
  c_direct    direct substitution on whole-period averages, (g_TFP bar - b bar) / sK bar,
              with our values; the same with the printed 1.2, -0.6 and 0.35
  d_costs     labor share = compensation / (compensation + capital costs), full precision
  d_va        labor share = compensation / current-dollar value-added output

Usage:
    python3 diagnostics.py INPUTS_DIR OUT_DIR
Reads INPUTS_DIR/bls_pb_benchmarks.csv, bls_pb_labor_share_candidates.csv, x_figure4.csv.
Writes OUT_DIR/diagnostics.csv (whole-period values, percent per year; s_K a fraction).
"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from accounting import interval_table, load_x  # noqa: E402

J1 = {1950: 0.347, 1975: 0.331, 2000: 0.328, 2023: 0.420}  # Table J.1, page A-41
SIGMA = 0.2


def main():
    inp, out = sys.argv[1], sys.argv[2]
    bench = pd.read_csv(os.path.join(inp, "bls_pb_benchmarks.csv")).set_index("year").sort_index()
    cand = pd.read_csv(os.path.join(inp, "bls_pb_labor_share_candidates.csv")).set_index("year")
    years = list(bench.index)
    xcsv = os.path.join(inp, "x_figure4.csv")
    xfig = load_x(xcsv, "Private business", years)
    xconst = load_x(xcsv, "Private business", years, 2.00)

    def whole(df):
        return df.iloc[-1]

    runs = {}
    runs["base"] = whole(interval_table(bench, xfig, SIGMA))
    runs["a_xconst"] = whole(interval_table(bench, xconst, SIGMA))
    runs["b1_skJ1"] = whole(interval_table(bench, xfig, SIGMA, sk_override=J1))
    bj = bench.copy()
    bj["s_L"] = [1 - J1[y] for y in bj.index]
    runs["b2_shareJ1"] = whole(interval_table(bj, xfig, SIGMA))
    for col, name in [("s_L_comp_over_costs", "d_costs"), ("s_L_comp_over_va", "d_va")]:
        bc = bench.copy()
        bc["s_L"] = cand.loc[bc.index, col]
        runs[name] = whole(interval_table(bc, xfig, SIGMA))
    rows = []
    for k, r in runs.items():
        rows.append(dict(variant=k, g_A=r.g_A, x=r.x, b=r.b, g_TFP=r.g_TFP, s_K=r.s_K,
                         d=r.d, g_B=r.g_B, direct_substitution=None))
    b = runs["base"]
    rows.append(dict(variant="c_direct_ours", g_A=b.g_A, x=b.x, b=b.b, g_TFP=b.g_TFP, s_K=b.s_K,
                     d=None, g_B=None, direct_substitution=(b.g_TFP - b.b) / b.s_K))
    rows.append(dict(variant="c_direct_printed", g_A=1.9, x=2.0, b=-0.6, g_TFP=1.2, s_K=0.35,
                     d=None, g_B=None, direct_substitution=(1.2 + 0.6) / 0.35))
    df = pd.DataFrame(rows)
    os.makedirs(out, exist_ok=True)
    df.to_csv(os.path.join(out, "diagnostics.csv"), index=False, float_format="%.4f")
    print(df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))


if __name__ == "__main__":
    main()

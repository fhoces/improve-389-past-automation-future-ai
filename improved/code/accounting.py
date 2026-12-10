"""Growth accounting by interval for Table 6, Panel A, private business, of
Jones and Tonetti, "Past Automation and Future AI" (Version 1.0, November 2026).

Equations from the Online Appendix, section F (pages A-22 and A-23):
  g_V,n   = log(V_tn / V_tn-1) / D_n                       (each level series V)
  sK_n    = (sK_tn-1 + sK_tn) / 2
  g_A,n   = g_Y/L,n - sigma/(1-sigma) * g_sL,n              (F.1)
  g_B,n   = (g_TFP,n - (1 - sK_n) g_A,n) / sK_n             (F.1)
  b_n     = g_A,n - x_n/(1-sigma)                           (F.2)
  d_n     = (g_TFP,n - b_n) / sK_n                          (F.2)
Whole-period values weight each interval by its length D_n.
sigma = 0.2 (paper, section 3.4).

Usage:
    python3 accounting.py BENCHMARKS_CSV X_CSV OUT_DIR [--sigma 0.2]
        [--sector "Private business"] [--x-constant X] [--sk-csv SK_CSV]
        [--tag NAME]

BENCHMARKS_CSV: year, TFP, Y, L, s_L (levels; s_L as a fraction).
X_CSV: sector, interval_start, interval_end, ..., x_percent (from read_figure4.py).
SK_CSV (optional): year, s_K (fraction); replaces 1 - s_L for the capital
  share in sK_n only (a diagnostic; g_sL still comes from BENCHMARKS_CSV).
--x-constant (optional): the same x (percent) in every interval (a diagnostic).
Writes OUT_DIR/table6_pb[_TAG].csv, rates in percent per year, s_K as a fraction.
"""
import argparse
import math
import os

import pandas as pd

COLUMNS = ["g_A", "x", "b", "g_TFP", "s_K", "d", "g_B", "g_YL", "g_sL"]


def interval_table(bench, x_by_interval, sigma, sk_override=None):
    """bench: DataFrame indexed by year with TFP, Y, L, s_L.
    x_by_interval: dict (start, end) -> x in percent.
    Returns a DataFrame with one row per interval and a 'whole' row."""
    years = sorted(bench.index)
    rows = []
    for t0, t1 in zip(years[:-1], years[1:]):
        D = t1 - t0
        g = lambda v: math.log(bench.loc[t1, v] / bench.loc[t0, v]) / D
        g_tfp = g("TFP")
        g_yl = g("Y") - g("L")
        g_sl = g("s_L")
        if sk_override is not None:
            sk = (sk_override[t0] + sk_override[t1]) / 2
        else:
            sk = ((1 - bench.loc[t0, "s_L"]) + (1 - bench.loc[t1, "s_L"])) / 2
        x = x_by_interval[(t0, t1)] / 100
        g_a = g_yl - sigma / (1 - sigma) * g_sl
        g_b = (g_tfp - (1 - sk) * g_a) / sk
        b = g_a - x / (1 - sigma)
        d = (g_tfp - b) / sk
        rows.append(dict(interval=f"{t0}-{t1}", D=D, g_A=g_a, x=x, b=b, g_TFP=g_tfp,
                         s_K=sk, d=d, g_B=g_b, g_YL=g_yl, g_sL=g_sl))
    df = pd.DataFrame(rows)
    total = df["D"].sum()
    whole = {"interval": f"{years[0]}-{years[-1]}", "D": total}
    for c in COLUMNS:
        whole[c] = (df[c] * df["D"]).sum() / total
    df = pd.concat([df, pd.DataFrame([whole])], ignore_index=True)
    for c in COLUMNS:
        if c != "s_K":
            df[c] = df[c] * 100
    return df


def load_x(path, sector, years, constant=None):
    pairs = list(zip(years[:-1], years[1:]))
    if constant is not None:
        return {p: constant for p in pairs}
    xs = pd.read_csv(path)
    xs = xs[xs["sector"] == sector]
    out = {(int(r.interval_start), int(r.interval_end)): float(r.x_percent)
           for r in xs.itertuples()}
    missing = [p for p in pairs if p not in out]
    if missing:
        raise SystemExit(f"no automation rate for intervals {missing} in {path}")
    return {p: out[p] for p in pairs}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("benchmarks")
    ap.add_argument("x_csv")
    ap.add_argument("out_dir")
    ap.add_argument("--sigma", type=float, default=0.2)
    ap.add_argument("--sector", default="Private business")
    ap.add_argument("--x-constant", type=float, default=None)
    ap.add_argument("--sk-csv", default=None)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    bench = pd.read_csv(a.benchmarks).set_index("year").sort_index()
    years = list(bench.index)
    xmap = load_x(a.x_csv, a.sector, years, a.x_constant)
    sk = None
    if a.sk_csv:
        s = pd.read_csv(a.sk_csv).set_index("year")["s_K"]
        sk = {int(k): float(v) for k, v in s.items()}
    df = interval_table(bench, xmap, a.sigma, sk)
    os.makedirs(a.out_dir, exist_ok=True)
    name = "table6_pb" + (f"_{a.tag}" if a.tag else "") + ".csv"
    df.to_csv(os.path.join(a.out_dir, name), index=False, float_format="%.4f")
    print(df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))


if __name__ == "__main__":
    main()

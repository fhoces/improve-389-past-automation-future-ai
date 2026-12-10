"""Prepare the BLS private business benchmarks for accounting.py.

Reads the MachineReadable sheet of the BLS total factor productivity workbooks
for major sectors (the historical file, linked SIC 1948-87 to NAICS 1987-present,
and optionally the current NAICS file), keeps the private business sector
(NAICS code PG), and writes year, TFP, Y, L, s_L at the benchmark years.

Also compares the two files on every year they share, for each series used, and
writes the largest gaps, so a vintage or linking difference shows up.

Usage:
    python3 prepare_bls.py OUT_DIR HISTORICAL_XLSX [CURRENT_XLSX]
        [--years 1950 1975 2000 2023]
Writes OUT_DIR/bls_pb_benchmarks.csv (s_L = the BLS labor share series), OUT_DIR/bls_pb_overlap.csv,
OUT_DIR/bls_pb_labor_share_candidates.csv (BLS share, compensation over combined
input costs, compensation over value-added output, at the benchmark years),
OUT_DIR/bls_pb_annual.csv (every year of the series used, from the first file).
"""
import argparse
import os

import openpyxl
import pandas as pd

SECTOR = "PG"
SERIES = {
    "TFP": ("Total factor productivity", "Index (2017=100)"),
    "Y": ("Real value-added output", "Index (2017=100)"),
    "L": ("Labor input", "Index (2017=100)"),
    "s_L": ("Labor share", "Percentage"),
    "s_K_bls": ("Capital share", "Percentage"),
    "comp": ("Labor compensation", "Billions of current dollars"),
    "capcost": ("Capital costs", "Billions of current dollars"),
    "va": ("Value-added output", "Billions of current dollars"),
}


def read(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = list(wb["MachineReadable"].iter_rows(values_only=True))
    head = rows[0]
    df = pd.DataFrame(rows[1:], columns=head)
    df = df[df["NAICS"] == SECTOR]
    out = {}
    for key, (measure, units) in SERIES.items():
        s = df[(df["Measure"] == measure) & (df["Units"] == units)]
        if s.empty:
            raise SystemExit(f"{path}: no series {measure} ({units}) for {SECTOR}")
        out[key] = s.set_index("Year")["Value"].astype(float)
    t = pd.DataFrame(out)
    t.index = t.index.astype(int)
    t["s_L_comp_over_va"] = t["comp"] / t["va"]
    t["s_L_comp_over_costs"] = t["comp"] / (t["comp"] + t["capcost"])
    return t.sort_index()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("historical")
    ap.add_argument("current", nargs="?")
    ap.add_argument("--years", type=int, nargs="+", default=[1950, 1975, 2000, 2023])
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    h = read(a.historical)
    missing = [y for y in a.years if y not in h.index or h.loc[y, ["TFP", "Y", "L", "s_L"]].isna().any()]
    if missing:
        raise SystemExit(f"benchmark years missing in {a.historical}: {missing}")
    h.to_csv(os.path.join(a.out_dir, "bls_pb_annual.csv"), index_label="year", float_format="%.10g")
    bench = h.loc[a.years, ["TFP", "Y", "L", "s_L"]]
    bench.to_csv(os.path.join(a.out_dir, "bls_pb_benchmarks.csv"), index_label="year")
    print(f"years in {os.path.basename(a.historical)}: {h.index.min()} to {h.index.max()}")
    print(bench.to_string())
    for alt in ("s_L_comp_over_va", "s_L_comp_over_costs"):
        gap = (h["s_L"] - h[alt]).abs().max()
        print(f"largest gap, BLS labor share against {alt}: {gap:.4f}")
    alts = h.loc[a.years, ["s_L", "s_L_comp_over_costs", "s_L_comp_over_va"]]
    alts.to_csv(os.path.join(a.out_dir, "bls_pb_labor_share_candidates.csv"), index_label="year",
                float_format="%.6f")
    if a.current:
        c = read(a.current)
        common = sorted(set(h.index) & set(c.index))
        rows = []
        for key in SERIES:
            diff = (h.loc[common, key] - c.loc[common, key]).abs()
            rel = (diff / c.loc[common, key].abs()).max()
            rows.append(dict(series=key, first_year=common[0], last_year=common[-1],
                             max_abs_diff=diff.max(), max_rel_diff=rel,
                             year_of_max=int(diff.idxmax())))
        ov = pd.DataFrame(rows)
        ov.to_csv(os.path.join(a.out_dir, "bls_pb_overlap.csv"), index=False, float_format="%.6g")
        print(f"years in {os.path.basename(a.current)}: {c.index.min()} to {c.index.max()}")
        print(ov.to_string(index=False))


if __name__ == "__main__":
    main()

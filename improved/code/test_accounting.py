"""Test of accounting.py on made-up data whose answers are known by hand.
The numbers here show only that the code runs as written; they are not results.

Made-up economy: benchmark years 1950, 1975, 2000, 2023; TFP grows 1 percent
a year, Y/L 2 percent, the labor share is constant at 0.65, x = 1.6 percent in
every interval, sigma = 0.2. Then g_A = 2, b = 2 - 1.6/0.8 = 0, d = 1/0.35.
A second case lets the labor share fall from 0.65 to 0.60 between 2000 and 2023.

Usage: python3 test_accounting.py   (prints PASS or exits with an error)
"""
import math
import os
import shutil
import subprocess
import sys
import tempfile

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))


def run(bench_rows, x_rows, extra=()):
    tmp = tempfile.mkdtemp(prefix="acc-test-")
    try:
        pd.DataFrame(bench_rows, columns=["year", "TFP", "Y", "L", "s_L"]).to_csv(
            os.path.join(tmp, "bench.csv"), index=False)
        pd.DataFrame(x_rows, columns=["sector", "interval_start", "interval_end", "x_percent"]).to_csv(
            os.path.join(tmp, "x.csv"), index=False)
        subprocess.run([sys.executable, os.path.join(HERE, "accounting.py"),
                        os.path.join(tmp, "bench.csv"), os.path.join(tmp, "x.csv"),
                        os.path.join(tmp, "out"), *extra],
                       check=True, capture_output=True)
        out = os.path.join(tmp, "out")
        name = [f for f in os.listdir(out) if f.endswith(".csv")][0]
        return pd.read_csv(os.path.join(out, name)).set_index("interval")
    finally:
        shutil.rmtree(tmp)


def close(a, b, tol=1e-3):
    assert abs(a - b) < tol, (a, b)


def main():
    years = [1950, 1975, 2000, 2023]
    bench = [(y, 100 * math.exp(0.01 * (y - 1950)), 100 * math.exp(0.03 * (y - 1950)),
              100 * math.exp(0.01 * (y - 1950)), 0.65) for y in years]
    xr = [("Private business", a, b, 1.6) for a, b in zip(years[:-1], years[1:])]
    t = run(bench, xr)
    w = t.loc["1950-2023"]
    close(w["g_A"], 2.0); close(w["b"], 0.0); close(w["g_TFP"], 1.0)
    close(w["s_K"], 0.35, 1e-6); close(w["d"], 1 / 0.35)
    close(w["g_B"], (1.0 - 0.65 * 2.0) / 0.35)

    # Falling labor share in the last interval.
    bench2 = [list(r) for r in bench]
    bench2[3][4] = 0.60
    t2 = run([tuple(r) for r in bench2], xr)
    r = t2.loc["2000-2023"]
    g_sl = math.log(0.60 / 0.65) / 23
    g_a = 0.02 - 0.25 * g_sl
    sk = (0.35 + 0.40) / 2
    close(r["g_A"], 100 * g_a)
    close(r["s_K"], sk, 1e-6)
    close(r["d"], 100 * (0.01 - (g_a - 0.016 / 0.8)) / sk)
    # Whole period is the duration-weighted mean of the intervals.
    iv = t2.drop(index="1950-2023")
    close(t2.loc["1950-2023", "d"], (iv["d"] * iv["D"]).sum() / 73)

    # Switches: constant x and capital shares from a file.
    t3 = run(bench, xr, ["--x-constant", "2.0"])
    close(t3.loc["1950-2023", "x"], 2.0)
    tmp = tempfile.mkdtemp(prefix="acc-test-sk-")
    try:
        sk_path = os.path.join(tmp, "sk.csv")
        pd.DataFrame({"year": years, "s_K": [0.30] * 4}).to_csv(sk_path, index=False)
        t4 = run(bench, xr, ["--sk-csv", sk_path])
        close(t4.loc["1950-2023", "s_K"], 0.30, 1e-6)
        close(t4.loc["1950-2023", "d"], 1 / 0.30)
    finally:
        shutil.rmtree(tmp)
    print("PASS")


if __name__ == "__main__":
    main()

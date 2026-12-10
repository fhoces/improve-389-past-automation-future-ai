"""Read the interval automation rates off Figure 4 of Jones and Tonetti,
"Past Automation and Future AI" (Version 1.0, November 2026), PDF page 28.

The figure is drawn as vectors. This script finds the axis tick strokes and
their labels, takes each coloured series line, converts its vertices to
(year, x) and writes one row per vertex. Each vertex sits at the end year of
an interval (private business: 1975, 2000, 2023; agriculture: 1975, 2000, 2021).

Usage:
    python3 read_figure4.py PAPER_PDF OUT_CSV [--page 28] [--check-out FILE]
Checks the read against Table 4 (means 2.00 and 2.74) and Table 5 (agriculture's
last value 2.4); exit status 4 on a miss (plan Stop S4).

Needs PyMuPDF (import name fitz).
"""
import argparse
import csv
import sys
from collections import defaultdict

import fitz  # PyMuPDF

# Interval start year of each sector (paper Table 1 note, TXT line 847:
# "we use data for 1950, 1975, 2000, and 2021/3").
START_YEAR = 1950
SECTOR_BY_END_YEAR = {2023: "Private business", 2021: "Agriculture"}


def tick_axes(page):
    """Return the x-axis map (point -> year) and y-axis map (point -> value)
    from the tick strokes and the numbers printed next to them."""
    strokes = []
    for dr in page.get_drawings():
        for it in dr["items"]:
            if it[0] == "l" and (dr.get("width") or 0) < 1:
                strokes.append((it[1].x, it[1].y, it[2].x, it[2].y))
    # x ticks: short vertical strokes; y ticks: short horizontal strokes.
    xt = [s for s in strokes if abs(s[0] - s[2]) < 0.01 and 1 < abs(s[1] - s[3]) < 5]
    yt = [s for s in strokes if abs(s[1] - s[3]) < 0.01 and 1 < abs(s[0] - s[2]) < 5]
    words = page.get_text("words")

    def label_below(x, y):
        best = None
        for w in words:
            cx = (w[0] + w[2]) / 2
            if abs(cx - x) < 6 and 0 < w[1] - y < 10 and w[4].isdigit():
                best = float(w[4])
        return best

    def label_left(x, y):
        best = None
        for w in words:
            cy = (w[1] + w[3]) / 2
            if abs(cy - y) < 6 and 0 < x - w[2] < 10 and w[4].isdigit():
                best = float(w[4])
        return best

    xpairs = sorted({(round(s[0], 3), label_below(s[0], max(s[1], s[3]))) for s in xt})
    ypairs = sorted({(round(s[1], 3), label_left(min(s[0], s[2]), s[1])) for s in yt})
    xpairs = [p for p in xpairs if p[1] is not None]
    ypairs = [p for p in ypairs if p[1] is not None]
    if len(xpairs) < 2 or len(ypairs) < 2:
        sys.exit("could not find two labelled ticks on each axis")
    return xpairs, ypairs


def linear_map(pairs):
    """Least-squares line through (point, value) pairs; returns slope,
    intercept and the largest residual."""
    n = len(pairs)
    mx = sum(p for p, _ in pairs) / n
    my = sum(v for _, v in pairs) / n
    sxx = sum((p - mx) ** 2 for p, _ in pairs)
    sxy = sum((p - mx) * (v - my) for p, v in pairs)
    slope = sxy / sxx
    icpt = my - slope * mx
    resid = max(abs(icpt + slope * p - v) for p, v in pairs)
    return slope, icpt, resid


def series(page):
    """Vertices of the thick coloured lines, grouped by colour."""
    pts = defaultdict(set)
    for dr in page.get_drawings():
        if (dr.get("width") or 0) < 2 or dr.get("color") is None:
            continue
        col = tuple(round(c, 3) for c in dr["color"])
        for it in dr["items"]:
            if it[0] == "l":
                pts[col].add((round(it[1].x, 2), round(it[1].y, 2)))
                pts[col].add((round(it[2].x, 2), round(it[2].y, 2)))
    return {c: sorted(v) for c, v in pts.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("out_csv")
    ap.add_argument("--page", type=int, default=28, help="PDF page, 1-based")
    ap.add_argument("--check-out", default=None, help="file for the check lines (Stop S4)")
    a = ap.parse_args()
    page = fitz.open(a.pdf)[a.page - 1]
    xpairs, ypairs = tick_axes(page)
    xs, xi, xr = linear_map(xpairs)
    ys, yi, yr = linear_map(ypairs)
    print(f"x axis: {len(xpairs)} ticks, {xpairs[0]} .. {xpairs[-1]}, "
          f"{10 / xs:.3f} points per decade, max residual {xr:.4f} years")
    print(f"y axis: {len(ypairs)} ticks, {ypairs[0]} .. {ypairs[-1]}, "
          f"{-1 / ys:.3f} points per unit, max residual {yr:.5f}")
    rows = []
    for col, verts in series(page).items():
        conv = [(xi + xs * px, yi + ys * py) for px, py in verts]
        end = round(max(y for y, _ in conv))
        sector = SECTOR_BY_END_YEAR.get(end)
        print(f"colour {col}: {len(conv)} vertices, years "
              + ", ".join(f"{y:.2f}" for y, _ in conv) + f" -> {sector}")
        if sector is None:
            continue
        for yr_, x in conv:
            rows.append((sector, round(yr_), yr_, x))
    sectors = {r[0] for r in rows}
    if sectors != set(SECTOR_BY_END_YEAR.values()):
        sys.exit(f"sectors found {sorted(sectors)}: expected private business and agriculture")
    with open(a.out_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sector", "interval_start", "interval_end", "end_year_read", "x_percent"])
        for sector in sorted(sectors):
            srows = sorted(r for r in rows if r[0] == sector)
            prev = START_YEAR
            for _, end, yr_read, x in srows:
                w.writerow([sector, prev, end, f"{yr_read:.3f}", f"{x:.4f}"])
                prev = end
    # Checks against Table 4 (duration-weighted means) and Table 5.
    lines = []
    means = {}
    for sector in sorted(sectors):
        srows = sorted(r for r in rows if r[0] == sector)
        prev, num, den = START_YEAR, 0.0, 0
        for _, end, _, x in srows:
            num += (end - prev) * x
            den += end - prev
            prev = end
        means[sector] = (num / den, srows[-1][3])
        lines.append(f"{sector}: interval x = " + ", ".join(f"{r[3]:.4f}" for r in srows)
                     + f"; duration-weighted mean {num / den:.4f}")
    ok = True
    for label, val, paper, dec, where in [
            ("Private business duration-weighted mean", means["Private business"][0], 2.00, 2, "Table 4"),
            ("Agriculture duration-weighted mean", means["Agriculture"][0], 2.74, 2, "Table 4"),
            ("Agriculture last interval (2000-2021)", means["Agriculture"][1], 2.4, 1, "Table 5")]:
        same = round(val, dec) == round(paper, dec)
        ok &= same
        lines.append(f"{label}: ours {val:.4f}, rounds to {round(val, dec)}, paper {paper} ({where}): "
                     + ("pass" if same else "FAIL"))
    lines.append("Figure 4 read (Stop S4 check): " + ("PASS" if ok else "FAIL (Stop S4)"))
    print("\n".join(lines))
    if a.check_out:
        with open(a.check_out, "w") as f:
            f.write("\n".join(lines) + "\n")
    if not ok:
        sys.exit(4)


if __name__ == "__main__":
    main()

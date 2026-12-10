"""Checks against the authors (plan actions 9 and 10).

Holds the whole-period row of table6_pb.csv to the printed values of
Jones and Tonetti (Version 1.0 and its Online Appendix), then applies the match
rule for the main output, the automation boost d bar:
  within 4 percent of 4.9 (4.70 to 5.10), and rounds to 4.9 (4.85 to 4.95), same sign.

Usage:
    python3 compare.py OUT_DIR      (reads OUT_DIR/table6_pb.csv, writes OUT_DIR/checks.txt)
"""
import os
import sys

import pandas as pd

# (column, printed value, decimals printed, where)
PRINTED = [
    ("g_A", 1.9, 1, "Table 2 (PDF page 20)"),
    ("g_A", 1.95, 2, "implied by b bar = -0.55 and x bar = 2.00 (pages A-23, A-38, A-39)"),
    ("x", 2.00, 2, "Table 4 (PDF page 28); Table D.1 (page A-18)"),
    ("b", -0.6, 1, "Table 6, Panel A (PDF page 31)"),
    ("b", -0.55, 2, "Z0 = -1.05 less psi_l0 = 0.5 (pages A-38, A-39)"),
    ("g_TFP", 1.16, 2, "endpoints (page A-18)"),
    ("g_TFP", 1.2, 1, "Table 2 (PDF page 20); Table 6"),
    ("s_K", 0.347, 3, "page A-18"),
    ("s_K", 0.35, 2, "Table 2; Table 6"),
    ("g_B", -0.3, 1, "Table 2 (PDF page 20)"),
    ("d", 4.9, 1, "Table 6, Panel A, private business (PDF page 31)"),
    ("d", 4.93, 2, "page A-19, after equation (D.22)"),
]


def main():
    out = sys.argv[1]
    t = pd.read_csv(os.path.join(out, "table6_pb.csv"))
    w = t.iloc[-1]
    lines = [f"Checks against the authors, whole period {w['interval']} (percent per year; s_K a fraction)",
             "column  ours      paper   ours rounded as printed  gap      where"]
    for col, val, dec, where in PRINTED:
        ours = float(w[col])
        same = round(ours, dec) == round(val, dec)
        lines.append(f"{col:7s} {ours:8.4f}  {val:6.3f}  {round(ours, dec):<8} "
                     f"{'same' if same else 'differs':8s} {ours - val:+.4f}  {where}")
    d = float(w["d"])
    in_band = 4.70 <= d <= 5.10
    rounds = 4.85 <= d < 4.95
    lines.append("")
    lines.append(f"Main output: automation boost d bar = {d:.4f} against 4.9 (Table 6) and 4.93 (page A-19); "
                 f"gap {d - 4.9:+.4f} ({100 * (d - 4.9) / 4.9:+.2f} percent of 4.9), {d - 4.93:+.4f} against 4.93.")
    lines.append(f"Match rule: within 4 percent of 4.9 (4.70 to 5.10): {'yes' if in_band else 'no'}; "
                 f"rounds to 4.9 (4.85 to 4.95): {'yes' if rounds else 'no'}; same sign: {'yes' if d > 0 else 'no'}.")
    if in_band and rounds:
        verdict = "MATCH"
    elif in_band:
        verdict = "WITHIN 4 PERCENT, DOES NOT ROUND TO 4.9 (plan: report both, the project lead rules)"
    else:
        verdict = "MISS (Stop S5)"
    lines.append(f"Verdict: {verdict}")
    with open(os.path.join(out, "checks.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

# Improvement report: Past Automation and Future AI: How Weak Links Tame the Growth Explosion

| | |
|---|---|
| Study | Past Automation and Future AI: How Weak Links Tame the Growth Explosion |
| Authors | Charles I. Jones and Christopher Tonetti |
| Version used | Version 1.0, November 2026 |
| Census score before | 2 of 6 since 26 December 2026: method described in detail; no code or data published by the authors. Before that date: 3 of 6: data public, the authors' code not published |
| Census score after | 5 of 6 since 29 December 2026 (matches, from processed data or inputs as printed), under the match rule of that date: within 10 percent of the printed number (note of 29 December 2026 below). Before: 4 of 6 since 29 December 2026 (runs, does not match): re-runs with our code from public BLS data prepared by us, the automation rates taken as printed from Figure 4; within 4 percent of the paper's main number, but it does not round to the printed digits. Filed at 5 on 10 December 2026 (note of 29 December 2026 below) |
| Date | 10 December 2026 |
| Done by | Claude Opus 5.5, as the agent that wrote the code and as a second agent that advised it and checked the work, under the census project's improvement protocol |
| Cost | 7.68 dollars at list prices (writing and running the code 3.18; search for materials, advice, the data downloads and checks 4.50). Writing the improvement plan cost 3.17 more |

## Note of 29 December 2026: the level under the full match rule

On 29 December 2026 the project lead ruled that every improvement is scored by the full match rule of the census project: within
4 percent of the printed number in the same direction, and, when the printed number has one or two digits, it must also round to the
printed digits. The main number here, 4.84, is 1.2 percent below the printed 4.9 but rounds to 4.8; it is also 1.8 percent below the
4.93 of the appendix and does not round to it. Under the full rule it is a miss, and the study moves from 5 to 4 of 6 (the chain runs,
the number does not match). The ruling of the project lead that had counted a gap within 4 percent as a match no longer decides the
level. Nothing in the code or the outputs changed. A diagnostic of section 4, the appendix's printed capital shares in place of the
current BLS release, gives 4.86; it puts printed values in place of data prepared by us and was not adopted as a form of the chain.

## 1. Summary
The authors' code is not published. This repository adds Python code, written from the paper's appendix, for its main
number: the automation boost for the private business sector, 1950 to 2023 (Table 6, Panel A), printed as 4.9 percentage
points a year (4.93 in the appendix). On public BLS data it gives 4.84, 1.2 percent below 4.9. The score rose from 3 to 5
of 6 by the project lead's ruling that a gap within 4 percent is a match; since 29 December 2026, under the full match
rule, it was 4 of 6 for some hours, because the number rounds to 4.8, not 4.9. It is 5 of 6 now, up from 2 (notes of 29 and 31 December 2026).

## 2. What the authors published
The paper and its appendix, with no code. Details in `original/README.md`.

## 3. What was improved
- **Data preparation** (`improved/code/prepare_bls.py`): the private business series of the BLS productivity accounts
  (total factor productivity, output, labor input, labor share) at the benchmark years 1950, 1975, 2000 and 2023.
- **The automation rates** (`read_figure4.py`): the interval rates read from Figure 4 as vectors, since the
  model-drawn rates are not published as numbers. The read is checked on the two means the tables print.
- **The accounting** (`accounting.py`): equations F.1 and F.2 of the appendix with the paper's baseline sigma of 0.2,
  interval by interval, then the duration-weighted average.
- **Checks** (`data_gate.py`, `compare.py`), **diagnostics** (`diagnostics.py`) and a **test** on made-up numbers with
  answers known by hand (`test_accounting.py`).
- Every choice, with its page, in `improved/out/choices.tsv`.

## 4. How it was checked
- The data, before any result: capital shares 34.7, 33.1 and 32.8 percent at 1950, 1975 and 2000, exactly the
  appendix's Table J.1; at 2023, 42.6 against 42.0 (the BLS revised the data after the paper). Total factor productivity
  growth 1.17 against 1.16.
- The Figure 4 read: private business mean 1.995 against the printed 2.00; agriculture 2.743 against 2.74.
- The main number: 4.84 against 4.9 (Table 6) and 4.93 (page A-19); 1.2 percent below 4.9. Other whole-period values
  against the paper are in `improved/out/checks.txt`: most agree at the printed rounding, some differ in the last digit.
- The run was repeated by the second agent from a fresh copy of the code: the same output files, byte for byte.
- The likely cause of the gap is the data vintage: the paper used the 2025 BLS release, this run the release of
  November 2026, which is the only one posted. Diagnostics (never the result) show that the appendix's capital shares
  move the number to 4.86 and a constant automation rate of 2.00 to 4.95.

## 5. What it does not do
- It does not re-draw the automation rates with the authors' language-model method; they are taken as printed.
- It does not build Panels B and C of Table 6, the counterfactuals of Table 7, or the other sectors.

## 6. Choices the paper does not state
All in `improved/out/choices.tsv`. The main ones: which labor share series (the BLS series reproduces Table J.1
exactly), which year each Figure 4 point stands for, and the use of the current BLS release.

## 7. How to get the data
See `improved/inputs/SOURCES.txt`.

## 8. How to run it
Command in the top README.

## 9. Files
- `original/`: a README on what the authors published and where we looked.
- `improved/`: the code, the outputs (`out/`), and the input sources and hashes.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. This report was written under the earlier rule (within 4 percent, and in some cases rounding to the printed digits). Nothing in the code or the outputs changed. 4.84 against the printed 4.9 is 1.2 percent below: a match. The study is back at 5 of 6, its level from 10 December 2026 until the full match rule moved it to 4 earlier on 29 December 2026 (note above).

29 December 2026: level 4 to 5, match rule changed to within 10 percent of the printed number (was 4 percent and rounding).

## Note of 31 December 2026: the level of the study

The levels stated in this repository were compared with the census on this date and corrected. Nothing in the code or the results changed. The study as published has been at 2 since 26 December 2026, when a new search confirmed that its authors published no code and no data; this repository still said 3.

31 December 2026: as published 2 of 6; with this improvement 5 of 6.

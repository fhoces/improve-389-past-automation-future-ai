# Improvement of "Past Automation and Future AI: How Weak Links Tame the Growth Explosion" (Jones and Tonetti)

Version 1.0, November 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

**Levels as of 31 December 2026.** The study as published: 2 of 6. With this improvement: 5 of 6. The study as published has been at 2 since 26 December 2026, when a new search confirmed that its authors published no code and no data; this repository still said 3. See the note of that date at the end of the report.

**Level since 29 December 2026: 5 of 6.** The census project's match rule changed that day to within 10 percent of the printed number, with no rounding condition; see the note of that date at the end of the report. 29 December 2026: level 4 to 5, match rule changed to within 10 percent of the printed number (was 4 percent and rounding).

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 10 December 2026. It holds code and its outputs, and no input data. The main number, 4.84 against the printed 4.9,
is 1.2 percent below it: a match under the rule since 29 December 2026.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published no code, and where we looked | (nothing of the authors' to copy) |
| `improved/` | Python code for the paper's main number (the automation boost for the private business sector, 1950 to 2023, Table 6) from public BLS data, the outputs, the checks against the paper, and a test | the census project |

## How to get the data

Two public BLS workbooks and the paper's PDF, listed with addresses and hashes in `improved/inputs/SOURCES.txt`.

## Running

Python 3 with pandas, openpyxl and PyMuPDF. Put the two workbooks in `improved/inputs/`, then:

    bash improved/code/run_all.sh improved JonesTonetti_Automation.pdf python3

It prints the verdict lines and PASS for the test, and writes `improved/out/` (as committed here).

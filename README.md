# Improvement of "Past Automation and Future AI: How Weak Links Tame the Growth Explosion" (Jones and Tonetti)

Version 1.0, November 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 10 December 2026. It holds code and its outputs, and no input data.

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

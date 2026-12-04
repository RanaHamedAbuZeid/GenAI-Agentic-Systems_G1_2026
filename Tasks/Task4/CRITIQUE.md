# CRITIQUE.md — Review of the code Copilot generated

Module A (shipping fee calculator). Copilot model: Copilot Fusion → GPT-6 Luna (Agent and Plan);
inline completions for `main()`. Tests were written before any code (commit `a778e8f`).

Commits:
| Commit | Who | What |
|---|---|---|
| `a778e8f` | Me | SPEC.md, rules file, README, tests — before any code |
| `a501982` | Copilot (Agent) | make_data.py + orders.csv |
| `6915dab` | Copilot (Plan → Implement Plan) | `shipping_fee()` + zone table |
| `9ac3e08` | Copilot (Inline) | `main()` command — kept exactly as suggested |
| `45cd54a` | Me | My fix of `main()`, plus SPEC rule 7 and one new test |

## 1. What Copilot got right

| # | What it did well | How I know |
|---|---|---|
| R1 | `make_data.py` kept every tricky row with the exact value I asked for, and did not "clean them up": weight 2.00, weight 2.01, total 1500.00, `"  gIZa "` with its spaces, `Tanta`, weight 0.00 (ORDER-031 to ORDER-036). The seed is fixed (`random.seed(42)`). | Opened orders.csv and checked rows 31–36 by hand. Ran `python make_data.py` a second time: same SHA256 (`cf5a5788…`), so the file is the same on every run. 36 rows, UTF-8, no BOM. |
| R2 | `shipping_fee()` handles both boundaries correctly with `Decimal`: part of a kg rounds **up** (`to_integral_value(rounding=ROUND_CEILING)`), and free shipping uses `>= Decimal("1500.00")`, not `>`. No float anywhere. | `python -m pytest -v` at commit `6915dab`: all 9 function checks passed (Checks 1–8 + negative weight), e.g. Giza 2.01 kg → 60.00, Aswan total 1500.00 → 0.00, Luxor 5.0 kg / 1499.99 → 115.00. Same result on my Windows laptop (Python 3.11.9) and on Linux. |
| R3 | It followed the rules file: the plan said "Leave SPEC.md and tests unchanged", and it did not touch them. | `git diff a778e8f 6915dab -- SPEC.md tests/` is empty. |

## 2. What Copilot got wrong

### Problem 1 — The command ignores the SPEC: it takes one order, not orders.csv
| Field | Detail |
|---|---|
| Code | `if len(argv) != 4: print("Usage: shipping.py <governorate> <weight_kg> <order_total>")` (commit `9ac3e08`) |
| Input that showed it | `python shipping.py orders.csv` |
| Expected vs got | 36 lines like `ORDER-032: 60.00 EGP`, exit 1 (two error rows) **vs** only the usage line, exit 1 |
| How I found it | The two CLI tests failed (`assert [] == ['T1: 60.00 EGP', …]` — nothing printed); then I ran the command myself |
| Why it matters | Nool needs the fee for every order in the file. The inline suggestion only saw the open file (the 3-argument `shipping_fee`), not SPEC.md, so it guessed the interface. |

### Problem 2 — Looks right, gives a wrong result: a manual try passes, but the output is not what the SPEC asks for
| Field | Detail |
|---|---|
| Code | `print(f"Shipping fee: {fee}")` (commit `9ac3e08`) |
| Input that showed it | `python shipping.py Giza 2.01 300` |
| Expected vs got | `<order_id>: 60.00 EGP` **vs** `Shipping fee: 60.00` with exit 0 — the number is right, so a quick manual check says "it works" |
| How I found it | The CLI test compares exact lines; it failed. The manual run alone would have hidden it. |
| Why it matters | With no order_id, a fee cannot be matched to its order, and anything reading this output (e.g. a script or a person checking 36 orders) gets the wrong format. |

### Problem 3 — Errors stop the run, and a made-up error code hides real errors
| Field | Detail |
|---|---|
| Code | `except Exception: print("INVALID_INPUT"); return 1` and `except ValueError as e: print(e.args[0]); return 1` (commit `9ac3e08`) |
| Input that showed it | `python shipping.py Cairo abc 100` → `INVALID_INPUT` |
| Expected vs got | SPEC: print `<order_id>: ERROR <CODE>` and **carry on** with the next rows **vs** stop at the first error; `INVALID_INPUT` is not a code in SPEC.md |
| How I found it | Reading the diff, then running the command above; the CLI test expects 4 lines (2 errors in the middle) |
| Why it matters | One bad row would stop fees for all other orders. `except Exception` also catches programming mistakes (e.g. a typo raising `NameError`) and reports them as bad input, so bugs are hidden. |

### Smaller points
- `import sys` appears twice: inside `main()` (unused there) and inside the `if __name__ == "__main__":` block, instead of once at the top of the file.
- Only one blank line before `def main` (PEP 8 asks for two).
- In Agent/Plan mode Copilot wanted to run its own one-off check scripts instead of the project tests (`python -m pytest`, which the rules file names). I skipped the first one and allowed the second.

## 3. What I had to change

| # | Change | Why (problem no.) | How I checked it | Commit |
|---|---|---|---|---|
| 1 | `main()` takes one argument (the CSV path) and loops over rows with `csv.DictReader` | 1 | `test_cli_prints_errors_and_exits_1` and `test_cli_exit_0_when_all_rows_valid` pass; `python shipping.py orders.csv` prints 36 lines | `45cd54a` |
| 2 | Output is `<order_id>: <fee> EGP` | 2 | Same CLI tests compare exact lines | `45cd54a` |
| 3 | Error rows print `<order_id>: ERROR <CODE>`, then `continue`; exit code 1 at the end if any row failed | 3 | CLI test: errors on rows 2–3, row 4 still printed, exit 1; orders.csv: ORDER-035/036 show errors and exit is 1 | `45cd54a` |
| 4 | Removed `except Exception` and `INVALID_INPUT`; only `ValueError` (SPEC codes) and `InvalidOperation` are caught | 3 | Full test run green (12 passed) | `45cd54a` |
| 5 | Open the file with `encoding="utf-8-sig"` | (rules file; Arabic names + Excel BOM) | CLI test writes the CSV **with a BOM** and Arabic names — passes | `45cd54a` |
| 6 | A weight/total that is not a number (`abc`, empty) prints `ERROR INVALID_NUMBER` instead of crashing — new SPEC rule 7 + new test | Found while testing my own fix: `Decimal("abc")` raises `InvalidOperation`, which is **not** a `ValueError`, so the run crashed | New test `test_cli_bad_number_is_reported_not_crash` passes; before the change the same file gave a traceback | `45cd54a` |
| 7 | `import csv` / `import sys` once at the top; two blank lines before `def main` | Smaller points | Tests green | `45cd54a` |

`shipping_fee()` was not changed. Final run: `python -m pytest -v` → **12 passed**. Module: 87 lines.

### Changes to SPEC.md or tests after building started
- **SPEC.md:** added rule 7, one edge case and Check 9 (all marked "added later"). Why: the SPEC never said what happens with a non-numeric weight or total, and a crash would break the "never skip a bad row silently" rule.
- **tests/:** added one new test for Check 9. No existing test was edited.

## 4. Reflection

I would trust Copilot again for small, well-specified pieces: the data generator and `shipping_fee()` were right the first time, including the two boundaries I was most worried about (2.01 kg and exactly 1500.00), because the rules were written in SPEC.md and Copilot was pointed at it.
I would not trust inline suggestions for anything that depends on the spec. The inline completion only looked at the open file, guessed a different command, and the result "worked" when I tried it by hand — only the tests I wrote first showed it was wrong.
The bug I almost missed was my own: `Decimal("abc")` raises `InvalidOperation`, not `ValueError`, so writing the edge cases down matters as much as checking Copilot.
The line I would add to `.github/copilot-instructions.md`: "The command is `python shipping.py orders.csv` and prints `<order_id>: <fee> EGP` or `<order_id>: ERROR <CODE>` for every row — never `except Exception`."

## Bonus — Step 4 redone with Claude Code

Claude Code read SPEC.md and the tests before writing, so it built the right command first time (11/11 tests at `6915dab`) where Copilot Inline, seeing only the open file, guessed a one-order command.
It still made up things the SPEC left open (`INVALID_TOTAL`, exit code 2), but said so in its report instead of doing it silently — the gap was in my SPEC, not in the tool. Details: `bonus/BONUS.md`.

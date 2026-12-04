# Bonus — Step 4 (`main()`) redone with Claude Code

**Question:** would Claude Code get the step right that Copilot Inline got wrong?

## How it was run (fair start)
- Clean copy of the repo at commit `6915dab` (after `shipping_fee()`, before any `main()`),
  so it saw the same SPEC.md, rules file and tests Copilot had — not my fix, not SPEC rule 7.
  PROMPTS.md was left out so it could not read what happened with Copilot.
  Start file: `bonus/start_shipping_6915dab.py`.
- A fresh Claude Code agent (no memory of this work). Prompt:
  > Complete shipping.py by adding a function `def main(argv: list[str]) -> int:` and the
  > `if __name__ == "__main__":` block that runs it. Do not change SPEC.md,
  > .github/copilot-instructions.md, or anything in tests/.
- Result file: `bonus/shipping_claude_code.py` (83 lines).

## What it did
- Read 9 files before writing: README, **SPEC.md**, the rules file, shipping.py, **both test files**,
  make_data.py, .gitignore, orders.csv.
- Wrote `main()` that reads the CSV with `utf-8-sig`, prints `<order_id>: <fee> EGP` or
  `<order_id>: ERROR <CODE>`, carries on after a bad row, and returns 1 if any row failed.
- Ran `python -m pytest -q` itself and ran the command on orders.csv. Did not touch SPEC or tests.

## How I checked it
| Check | Result |
|---|---|
| `python -m pytest` (the 11 tests at `6915dab`) | **11 passed** (Copilot Inline: 9 passed, 2 failed) |
| `python shipping.py orders.csv` | 36 lines, ORDER-035/036 show errors, exit 1 — correct |
| Weight `abc` | `ERROR INVALID_WEIGHT`, run carries on — no crash |
| Total `xyz` | `ERROR INVALID_TOTAL` — a code it **invented** (not in that SPEC) |
| No file given | usage on stderr, exit **2** — not defined in the SPEC |

It also handled the `Decimal("abc")` → `InvalidOperation` case that my own first fix missed.
It did not match my later SPEC rule 7 (`INVALID_NUMBER`), which it never saw — so my Check 9 test
would fail on it; that is a difference in specs, not a bug.

## Two lines on what was different
Claude Code read SPEC.md and the tests before writing, so it built the right command first time
(11/11 tests) where Copilot Inline, seeing only the open file, guessed a one-order command.
It still made up things the SPEC left open (`INVALID_TOTAL`, exit code 2), but it said so in its
report instead of doing it silently — the gap was in my SPEC, not in the tool.

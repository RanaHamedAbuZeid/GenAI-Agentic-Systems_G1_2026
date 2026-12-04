# Nool Shipping Fee Calculator — Week 4 Task (Build It with Copilot, Then Critique It)

Module A: given a governorate, a parcel weight and an order total, return the
shipping fee in EGP. Python 3.11+, standard library only (pytest for tests).

See `SPEC.md` for the rules, `PROMPTS.md` for every Copilot prompt, and
`CRITIQUE.md` for the review of the generated code.

## Setup (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install pytest
```

## 1. Generate the data
```powershell
python make_data.py        # writes orders.csv (fixed seed, same file every run)
```

## 2. Run the module
```powershell
python shipping.py orders.csv
```
Prints `<order_id>: <fee> EGP` or `<order_id>: ERROR <CODE>` for each order.
Exit code is 1 if any row had an error, otherwise 0.

## 3. Run the tests
```powershell
python -m pytest -v
```

## Files
| File | What it holds |
|---|---|
| `SPEC.md` | The spec, written before the code |
| `.github/copilot-instructions.md` | Rules file for Copilot |
| `make_data.py` | Generates `orders.csv` |
| `orders.csv` | 20–50 synthetic rows, all tricky rows included |
| `shipping.py` | The module |
| `tests/` | pytest checks |
| `PROMPTS.md` | Every prompt, mode, model and outcome |
| `CRITIQUE.md` | What Copilot got right, wrong, and what was changed |

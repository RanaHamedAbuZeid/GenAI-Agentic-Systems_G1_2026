# SPEC — Nool Shipping Fee Calculator (Module A)

## What it does
Given a governorate, a parcel weight (kg) and an order total (EGP), return the
shipping fee in EGP. A command reads `orders.csv` and prints the fee for each order.

## Inputs and outputs
- Function: `shipping_fee(governorate: str, weight_kg: Decimal, order_total: Decimal) -> Decimal`
  - Returns the fee with 2 decimals (e.g. `Decimal("60.00")`).
  - Raises `ValueError("UNKNOWN_GOVERNORATE")` or `ValueError("INVALID_WEIGHT")`.
- Command: `python shipping.py orders.csv`
  - `orders.csv` columns: `order_id, customer, governorate, weight_kg, order_total` (UTF-8).
  - Prints one line per order: `<order_id>: <fee> EGP`, or `<order_id>: ERROR <CODE>`.
  - An error row is never skipped silently: it is printed, the command carries on,
    and exits with code 1 at the end. Otherwise exit code 0.

## Rules
| Zone | Base fee | Governorates |
|---|---|---|
| 1 | 50 EGP | Cairo, Giza |
| 2 | 65 EGP | Alexandria, Qalyubia, Sharqia, Gharbia, Dakahlia, Beheira, Monufia |
| 3 | 85 EGP | Aswan, Luxor, Qena, Sohag, Assiut, Minya, Red Sea, Matrouh |

1. Names match ignoring upper/lower case and surrounding spaces. Any other name → `UNKNOWN_GOVERNORATE`.
2. The base fee covers up to 2 kg (2.00 kg included).
3. Each extra kg **or part of a kg** above 2 kg adds 10 EGP (rounded **up**): 2.01 kg → +10, 3.01 kg → +20.
4. Free shipping (0.00) when the order total is **1,500.00 EGP or more**.
5. Weight must be above 0, otherwise `INVALID_WEIGHT`.
6. Money and weight use `Decimal`, never `float`.
7. *(Added after building started, see CRITIQUE.md)* In the command, a weight or total that is
   not a number (e.g. `abc` or empty) → `<order_id>: ERROR INVALID_NUMBER`; the run carries on.

## Edge cases
- Weight exactly 2.0 → no extra fee (boundary of rule 2).
- Weight 2.01 → +10 (part of a kg rounds up).
- Order total exactly 1500.00 → free (rule 4 says "or more").
- `"  gIZa "` → treated as Giza.
- Weight 0 (or negative) → `INVALID_WEIGHT`.
- Unknown governorate (e.g. "Tanta") → `UNKNOWN_GOVERNORATE`.
- Weight `abc` in the CSV → `INVALID_NUMBER`, not a crash (added later).

## Checks (input → expected output)
| # | Governorate | Weight (kg) | Total (EGP) | Expected |
|---|---|---|---|---|
| 1 | Giza | 2.01 | 300.00 | 60.00 |
| 2 | Cairo | 2.0 | 300.00 | 50.00 |
| 3 | Alexandria | 3.01 | 500.00 | 85.00 |
| 4 | Aswan | 1.5 | 1500.00 | 0.00 |
| 5 | Luxor | 5.0 | 1499.99 | 115.00 |
| 6 | "  gIZa " | 1.0 | 100.00 | 50.00 |
| 7 | Tanta | 1.0 | 100.00 | UNKNOWN_GOVERNORATE |
| 8 | Cairo | 0 | 100.00 | INVALID_WEIGHT |
| 9 | CSV row: Cairo | abc | 100.00 | `X1: ERROR INVALID_NUMBER`, next row still printed, exit 1 (added later) |

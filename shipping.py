import csv
import sys
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_HALF_UP


ZONES = {
    "cairo": Decimal("50"),
    "giza": Decimal("50"),
    "alexandria": Decimal("65"),
    "qalyubia": Decimal("65"),
    "sharqia": Decimal("65"),
    "gharbia": Decimal("65"),
    "dakahlia": Decimal("65"),
    "beheira": Decimal("65"),
    "monufia": Decimal("65"),
    "aswan": Decimal("85"),
    "luxor": Decimal("85"),
    "qena": Decimal("85"),
    "sohag": Decimal("85"),
    "assiut": Decimal("85"),
    "minya": Decimal("85"),
    "red sea": Decimal("85"),
    "matrouh": Decimal("85"),
}


def shipping_fee(
    governorate: str,
    weight_kg: Decimal,
    order_total: Decimal,
) -> Decimal:
    if weight_kg <= Decimal("0"):
        raise ValueError("INVALID_WEIGHT")

    base_fee = ZONES.get(governorate.strip().lower())
    if base_fee is None:
        raise ValueError("UNKNOWN_GOVERNORATE")

    if order_total >= Decimal("1500.00"):
        return Decimal("0.00")

    extra_weight = weight_kg - Decimal("2")
    if extra_weight > 0:
        extra_kilos = extra_weight.to_integral_value(rounding=ROUND_CEILING)
        base_fee += Decimal("10") * extra_kilos

    return base_fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def main(argv: list[str]) -> int:
    """Read the orders CSV in argv[1] and print the fee for each order.

    Prints '<order_id>: <fee> EGP' or '<order_id>: ERROR <CODE>' per row.
    Returns 1 if any row had an error, otherwise 0 (SPEC.md).
    """
    if len(argv) != 2:
        print("Usage: python shipping.py orders.csv")
        return 1

    had_error = False
    # utf-8-sig also reads files saved by Excel with a BOM.
    with open(argv[1], encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            order_id = row["order_id"]
            try:
                fee = shipping_fee(
                    row["governorate"],
                    Decimal(row["weight_kg"]),
                    Decimal(row["order_total"]),
                )
            except InvalidOperation:
                # Decimal("abc") or Decimal("") is not a ValueError (SPEC rule 7).
                print(f"{order_id}: ERROR INVALID_NUMBER")
                had_error = True
                continue
            except ValueError as exc:
                # Error rows are printed, never skipped silently.
                print(f"{order_id}: ERROR {exc}")
                had_error = True
                continue
            print(f"{order_id}: {fee} EGP")

    return 1 if had_error else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

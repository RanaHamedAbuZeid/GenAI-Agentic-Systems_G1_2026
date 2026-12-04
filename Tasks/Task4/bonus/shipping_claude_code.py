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


def _parse_decimal(text: str | None, error_code: str) -> Decimal:
    try:
        value = Decimal((text or "").strip())
    except InvalidOperation:
        raise ValueError(error_code) from None
    if not value.is_finite():
        raise ValueError(error_code)
    return value


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python shipping.py orders.csv", file=sys.stderr)
        return 2

    had_error = False
    with open(argv[0], encoding="utf-8-sig", newline="") as csv_file:
        for row in csv.DictReader(csv_file):
            order_id = (row.get("order_id") or "").strip()
            try:
                weight = _parse_decimal(row.get("weight_kg"), "INVALID_WEIGHT")
                total = _parse_decimal(row.get("order_total"), "INVALID_TOTAL")
                fee = shipping_fee(row.get("governorate") or "", weight, total)
            except ValueError as error:
                had_error = True
                print(f"{order_id}: ERROR {error}")
            else:
                print(f"{order_id}: {fee} EGP")

    return 1 if had_error else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

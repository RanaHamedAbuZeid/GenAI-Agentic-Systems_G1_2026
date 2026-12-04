from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP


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

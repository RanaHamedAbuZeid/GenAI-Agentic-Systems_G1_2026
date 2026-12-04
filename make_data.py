import csv
import random
from decimal import Decimal
from pathlib import Path


ZONES = (
    ("Cairo", "Giza"),
    (
        "Alexandria",
        "Qalyubia",
        "Sharqia",
        "Gharbia",
        "Dakahlia",
        "Beheira",
        "Monufia",
    ),
    ("Aswan", "Luxor", "Qena", "Sohag", "Assiut", "Minya", "Red Sea", "Matrouh"),
)

ENGLISH_NAMES = ("Maya Hassan", "Omar Nabil", "Lina Farouk", "Karim Adel", "Nour Samir")
ARABIC_NAMES = ("مريم أحمد", "يوسف علي", "ليلى محمود", "عمر حسن", "نور الدين")
FIELDNAMES = ("order_id", "customer", "governorate", "weight_kg", "order_total")


def main():
    random.seed(42)
    orders = []

    for index in range(30):
        names = ENGLISH_NAMES if index % 2 == 0 else ARABIC_NAMES
        governorates = ZONES[index % len(ZONES)]
        weight = Decimal(random.randrange(50, 801)) / Decimal(100)
        total = Decimal(random.randrange(5000, 300001)) / Decimal(100)
        orders.append(
            (
                f"ORDER-{index + 1:03}",
                random.choice(names),
                random.choice(governorates),
                f"{weight:.2f}",
                f"{total:.2f}",
            )
        )

    orders.extend(
        (
            ("ORDER-031", "Boundary Case", "Cairo", "2.00", "300.00"),
            ("ORDER-032", "Boundary Case", "Giza", "2.01", "300.00"),
            ("ORDER-033", "Free Shipping Case", "Aswan", "1.50", "1500.00"),
            ("ORDER-034", "Spacing Case", "  gIZa ", "1.00", "100.00"),
            ("ORDER-035", "Unknown Governorate Case", "Tanta", "1.00", "100.00"),
            ("ORDER-036", "Invalid Weight Case", "Cairo", "0.00", "100.00"),
        )
    )

    output_path = Path(__file__).with_name("orders.csv")
    with output_path.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.writer(output_file)
        writer.writerow(FIELDNAMES)
        writer.writerows(orders)


if __name__ == "__main__":
    main()

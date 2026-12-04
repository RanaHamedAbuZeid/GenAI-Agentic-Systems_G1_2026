"""Checks from SPEC.md, written before the module exists.
Each test maps to one numbered check in SPEC.md, plus CLI behaviour."""
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import pytest

from shipping import shipping_fee

ROOT = Path(__file__).resolve().parent.parent
D = Decimal


# Checks 1-6: valid inputs -> expected fee (SPEC.md "Checks" table)
@pytest.mark.parametrize(
    "check, governorate, weight, total, expected",
    [
        (1, "Giza", "2.01", "300.00", "60.00"),       # part of a kg rounds up
        (2, "Cairo", "2.0", "300.00", "50.00"),       # exactly 2 kg: no extra
        (3, "Alexandria", "3.01", "500.00", "85.00"), # 65 + 2 x 10
        (4, "Aswan", "1.5", "1500.00", "0.00"),       # exactly 1500 is free
        (5, "Luxor", "5.0", "1499.99", "115.00"),     # just under 1500; 85 + 3 x 10
        (6, "  gIZa ", "1.0", "100.00", "50.00"),     # case and spaces ignored
    ],
)
def test_fee(check, governorate, weight, total, expected):
    fee = shipping_fee(governorate, D(weight), D(total))
    assert fee == D(expected)
    assert isinstance(fee, Decimal)                   # money must not be float
    assert str(fee) == expected                       # always 2 decimals


# Check 7: unknown governorate
def test_unknown_governorate():
    with pytest.raises(ValueError, match="UNKNOWN_GOVERNORATE"):
        shipping_fee("Tanta", D("1.0"), D("100.00"))


# Check 8: weight must be above 0 (0 and negative)
@pytest.mark.parametrize("weight", ["0", "-1.5"])
def test_invalid_weight(weight):
    with pytest.raises(ValueError, match="INVALID_WEIGHT"):
        shipping_fee("Cairo", D(weight), D("100.00"))


# CLI: error rows are printed (not skipped), the run continues, exit code 1
def test_cli_prints_errors_and_exits_1(tmp_path):
    csv_file = tmp_path / "orders.csv"
    csv_file.write_text(
        "order_id,customer,governorate,weight_kg,order_total\n"
        "T1,منى,Giza,2.01,300.00\n"
        "T2,Omar,Tanta,1.0,100.00\n"
        "T3,سارة,Cairo,0,100.00\n"
        "T4,Ali,Cairo,2.0,300.00\n",
        encoding="utf-8-sig",                         # Excel-style BOM on purpose
    )
    result = subprocess.run(
        [sys.executable, str(ROOT / "shipping.py"), str(csv_file)],
        capture_output=True, text=True, encoding="utf-8",
    )
    lines = result.stdout.strip().splitlines()
    assert lines == [
        "T1: 60.00 EGP",
        "T2: ERROR UNKNOWN_GOVERNORATE",
        "T3: ERROR INVALID_WEIGHT",
        "T4: 50.00 EGP",
    ]
    assert result.returncode == 1


def test_cli_exit_0_when_all_rows_valid(tmp_path):
    csv_file = tmp_path / "orders.csv"
    csv_file.write_text(
        "order_id,customer,governorate,weight_kg,order_total\n"
        "T1,Ali,Cairo,2.0,300.00\n",
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, str(ROOT / "shipping.py"), str(csv_file)],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert result.stdout.strip() == "T1: 50.00 EGP"
    assert result.returncode == 0


# Check 9 (added after building started, see CRITIQUE.md):
# a non-numeric weight must be reported, not crash the whole run
def test_cli_bad_number_is_reported_not_crash(tmp_path):
    csv_file = tmp_path / "orders.csv"
    csv_file.write_text(
        "order_id,customer,governorate,weight_kg,order_total\n"
        "X1,Ali,Cairo,abc,100.00\n"
        "X2,Ali,Cairo,1.0,100.00\n",
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, str(ROOT / "shipping.py"), str(csv_file)],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert result.stdout.strip().splitlines() == [
        "X1: ERROR INVALID_NUMBER",
        "X2: 50.00 EGP",
    ]
    assert result.returncode == 1

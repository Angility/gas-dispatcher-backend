from decimal import Decimal

import pytest

from app.domain.overrun_calculator import calculate_overrun


@pytest.mark.parametrize(
    "planned, actual, tolerance, expected",
    [
        # 1. Факт равен плану
        (Decimal(100), Decimal(100), Decimal(10), Decimal("0.000")),
        # 2. Факт внутри допуска
        (Decimal(100), Decimal(105), Decimal(10), Decimal("0.000")),
        # 3. Факт ровно на пороге
        (Decimal(100), Decimal(110), Decimal(10), Decimal("0.000")),
        # 4. Факт сверх порога
        (Decimal(100), Decimal(120), Decimal(10), Decimal("10.000")),
        # 5. Факт = 0
        (Decimal(100), Decimal(0), Decimal(10), Decimal("0.000")),
        # 6. План = 0
        (Decimal(0), Decimal(50), Decimal(10), Decimal("50.000")),
        # 7. Нестандартный допуск (15%)
        (Decimal(100), Decimal(120), Decimal(15), Decimal("5.000")),
        # 8. Округление с остатком
        (Decimal("33.333"), Decimal(40), Decimal(10), Decimal("3.334")),
        # 9. Новый кейс: округление самого порога (33.335 * 1.1 = 36.6685 -> 36.669)
        (Decimal("33.335"), Decimal("36.669"), Decimal(10), Decimal("0.000")),
    ],
    ids=[
        "1. fact_eq_plan",
        "2. within_tolerance",
        "3. exactly_at_thr",
        "4. overrun_above_threshold",
        "5. fact_is_zero",
        "6. plan_is_zero",
        "7. uncommon_tolerance_15",
        "8. rounder_with_a_remainder",
        "9. rounding_threshhold",
    ],
)
def test_calculate_overrun_valid_cases(
    planned: Decimal,
    actual: Decimal,
    tolerance: Decimal,
    expected: Decimal,
) -> None:
    assert calculate_overrun(planned, actual, tolerance) == expected


@pytest.mark.parametrize(
    "planned, actual, tolerance",
    [
        (Decimal(-100), Decimal(50), Decimal(10)),
        (Decimal(100), Decimal(-50), Decimal(10)),
        (Decimal(100), Decimal(50), Decimal(-10)),
    ],
    ids=["1. plan_is_negative", "2. fact_is_negative", "3. tolerance_is_negative"],
)
def test_calculate_overrun_negative_values_raise_error(
    planned: Decimal,
    actual: Decimal,
    tolerance: Decimal,
) -> None:
    with pytest.raises(ValueError):
        calculate_overrun(planned, actual, tolerance)

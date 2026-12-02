from decimal import Decimal

import pytest

from app.domain.supply_splitter import (
    SupplyAllocation,
    SupplyPlan,
    split_volume_by_supply,
)
from app.domain.volume_splitter import Allocation


@pytest.mark.parametrize(
    "allocation, supplies, expected",
    [
        # 1. Распределение по одной поставке
        (
            [Allocation(1, Decimal(100), Decimal(110))],
            [SupplyPlan(1, 1, Decimal(100))],
            [SupplyAllocation(1, 1, Decimal(110))],
        ),
        # 2. Распределение по двум поставкам
        (
            [
                Allocation(1, Decimal(100), Decimal(110)),
                Allocation(2, Decimal(200), Decimal(220)),
            ],
            [
                SupplyPlan(1, 1, Decimal(50)),
                SupplyPlan(1, 2, Decimal(50)),
                SupplyPlan(2, 1, Decimal(40)),
                SupplyPlan(2, 2, Decimal(60)),
            ],
            [
                SupplyAllocation(1, 1, Decimal(55)),
                SupplyAllocation(1, 2, Decimal(55)),
                SupplyAllocation(2, 1, Decimal(88)),
                SupplyAllocation(2, 2, Decimal(132)),
            ],
        ),
        # 3. Распределение с десятичными дробями по трем поставкам
        (
            [
                Allocation(1, Decimal(100), Decimal(110)),
                Allocation(2, Decimal(500), Decimal(550)),
            ],
            [
                SupplyPlan(1, 1, Decimal(50)),
                SupplyPlan(1, 2, Decimal(50)),
                SupplyPlan(2, 1, Decimal(10)),
                SupplyPlan(2, 2, Decimal(45)),
                SupplyPlan(2, 3, Decimal(45)),
            ],
            [
                SupplyAllocation(1, 1, Decimal(55)),
                SupplyAllocation(1, 2, Decimal(55)),
                SupplyAllocation(2, 1, Decimal(55)),
                SupplyAllocation(2, 2, Decimal("247.500")),
                SupplyAllocation(2, 3, Decimal("247.500")),
            ],
        ),
        # 4. Нулевой список договоров
        ([], [SupplyPlan(1, 1, Decimal(50)), SupplyPlan(1, 2, Decimal(50))], []),
        # 5. Распределение по трем равным поставкам, сумма процентов поставок по договору в пределах допуска 99.999
        (
            [Allocation(1, Decimal(100), Decimal(100))],
            [
                SupplyPlan(1, 1, Decimal("33.333")),
                SupplyPlan(1, 2, Decimal("33.333")),
                SupplyPlan(1, 3, Decimal("33.333")),
            ],
            [
                SupplyAllocation(1, 1, Decimal("33.333")),
                SupplyAllocation(1, 2, Decimal("33.333")),
                SupplyAllocation(1, 3, Decimal("33.334")),
            ],
        ),
        # 6. Нулевая доля поставки (поставка приостановлена)
        (
            [Allocation(1, Decimal(100), Decimal(110))],
            [SupplyPlan(1, 1, Decimal(0)), SupplyPlan(1, 2, Decimal(100))],
            [SupplyAllocation(1, 1, Decimal(0)), SupplyAllocation(1, 2, Decimal(110))],
        ),
        # 7. Пустой список договоров, пустой список поставок
        ([], [], []),
    ],
    ids=[
        "1. split_among_single_supply",
        "2. split_among_two_supplies",
        "3. split_among_three_supplies",
        "4. contract_list_is_empty",
        "5. supply_ratio_is_in_borders",
        "6. supply_is_stopped",
        "7. no_data",
    ],
)
def test_split_volume_by_supply(
    allocation: list[Allocation],
    supplies: list[SupplyPlan],
    expected: list[SupplyAllocation],
) -> None:
    assert split_volume_by_supply(allocation, supplies) == expected


@pytest.mark.parametrize(
    "allocation, supplies",
    [
        # 1. Ненулевой список договоров, пустой список поставок
        (
            [
                Allocation(1, Decimal(100), Decimal(110)),
                Allocation(2, Decimal(200), Decimal(220)),
            ],
            [],
        ),
        # 2. Ненулевой список договоров, сумма процентов поставок по договору вне допуска (99.999 - 100)
        (
            [
                Allocation(1, Decimal(100), Decimal(110)),
                Allocation(2, Decimal(200), Decimal(220)),
            ],
            [
                SupplyPlan(1, 1, Decimal(50)),
                SupplyPlan(1, 2, Decimal("49.998")),
                SupplyPlan(2, 1, Decimal(100)),
            ],
        ),
        # 3. Ненулевой список договоров, есть процент поставки более 100
        (
            [
                Allocation(1, Decimal(100), Decimal(110)),
                Allocation(2, Decimal(200), Decimal(220)),
            ],
            [
                SupplyPlan(1, 1, Decimal(50)),
                SupplyPlan(1, 2, Decimal("100.001")),
                SupplyPlan(2, 1, Decimal(0)),
            ],
        ),
        # 4. Ненулевой список договоров, есть процент поставки менее 0
        (
            [
                Allocation(1, Decimal(100), Decimal(110)),
                Allocation(2, Decimal(200), Decimal(220)),
            ],
            [
                SupplyPlan(1, 1, Decimal(50)),
                SupplyPlan(1, 2, Decimal("-0.001")),
                SupplyPlan(2, 1, Decimal(100)),
            ],
        ),
        # 5. Отсутствует поставка по одному из договоров
        (
            [
                Allocation(1, Decimal(100), Decimal(110)),
                Allocation(3, Decimal(100), Decimal(100)),
            ],
            [
                SupplyPlan(1, 1, Decimal(50)),
                SupplyPlan(1, 2, Decimal(49)),
                SupplyPlan(2, 1, Decimal(100)),
            ],
        ),
        (
            [
                Allocation(1, Decimal(100), Decimal(100)),
            ],
            [
                SupplyPlan(1, 1, Decimal(60)),
                SupplyPlan(1, 2, Decimal("40.001")),
                SupplyPlan(1, 3, Decimal(0)),
            ],
        ),
    ],
    ids=[
        "1. fact_above_zero_plan_is_empty",
        "2. total_supply_ratio_is_out_of_borders",
        "3. supply_ratio_above_100_is_detected",
        "4. supply_ratio_below_0_is_detected",
        "5. no_supply_for_the_contract",
        "6. negative_remaining_volume",
    ],
)
def test_split_supplies_invalid_inputs_raise_error(
    allocation: list[Allocation],
    supplies: list[SupplyPlan],
) -> None:
    with pytest.raises(ValueError):
        split_volume_by_supply(allocation, supplies)

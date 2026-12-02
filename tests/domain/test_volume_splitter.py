from decimal import Decimal

import pytest

from app.domain.volume_splitter import Allocation, ContractPlan, split_volume


@pytest.mark.parametrize(
    "actual_volume, plans, tolerance_percent, expected",
    [
        # 1. Нулевой факт
        (
            Decimal(0),
            [ContractPlan(1, Decimal(100)), ContractPlan(2, Decimal(50))],
            Decimal(10),
            [
                Allocation(1, Decimal(100), Decimal(0)),
                Allocation(2, Decimal(50), Decimal(0)),
            ],
        ),
        # 2. Факт меньше плана первого договора
        (
            Decimal(50),
            [ContractPlan(1, Decimal(100)), ContractPlan(2, Decimal(50))],
            Decimal(10),
            [
                Allocation(1, Decimal(100), Decimal(50)),
                Allocation(2, Decimal(50), Decimal(0)),
            ],
        ),
        # 3. Факт равен плану первого договора
        (
            Decimal(100),
            [ContractPlan(1, Decimal(100)), ContractPlan(2, Decimal(50))],
            Decimal(10),
            [
                Allocation(1, Decimal(100), Decimal(100)),
                Allocation(2, Decimal(50), Decimal(0)),
            ],
        ),
        # 4. Факт превышает план первого договора
        (
            Decimal(150),
            [ContractPlan(1, Decimal(100)), ContractPlan(2, Decimal(50))],
            Decimal(10),
            [
                Allocation(1, Decimal(100), Decimal(110)),
                Allocation(2, Decimal(50), Decimal(40)),
            ],
        ),
        # 5. Факт превышает суммарный план по договорам
        (
            Decimal(200),
            [ContractPlan(1, Decimal(100)), ContractPlan(2, Decimal(50))],
            Decimal(10),
            [
                Allocation(1, Decimal(100), Decimal(110)),
                Allocation(2, Decimal(50), Decimal(90)),
            ],
        ),
        # 6. Факт превышает план по единственному договору
        (
            Decimal(120),
            [ContractPlan(1, Decimal(100))],
            Decimal(10),
            [Allocation(1, Decimal(100), Decimal(120))],
        ),
        # 7. Тест обрыв посередине
        (
            Decimal(120),
            [
                ContractPlan(1, Decimal(100)),
                ContractPlan(2, Decimal(50)),
                ContractPlan(3, Decimal(30)),
            ],
            Decimal(10),
            [
                Allocation(1, Decimal(100), Decimal(110)),
                Allocation(2, Decimal(50), Decimal(10)),
                Allocation(3, Decimal(30), Decimal(0)),
            ],
        ),
        # 8. Нулевой факт, пустой список планов
        (Decimal(0), [], Decimal(10), []),
        # 9. Процент допуска 15
        (
            Decimal(150),
            [
                ContractPlan(1, Decimal(100)),
                ContractPlan(2, Decimal(50)),
                ContractPlan(3, Decimal(30)),
            ],
            Decimal(15),
            [
                Allocation(1, Decimal(100), Decimal(115)),
                Allocation(2, Decimal(50), Decimal(35)),
                Allocation(3, Decimal(30), Decimal(0)),
            ],
        ),
    ],
    ids=[
        "1. fact_is_zero",
        "2. fact_below_1st_contract_plan",
        "3. fact_eq_1st_contract_plan",
        "4. fact_above_1st_contract_plan",
        "5. fact_above_all_contract_plans",
        "6. fact_above_single_contract_pland",
        "7. fact_interrupts_in_the_middle",
        "8. fact_is_zero_plan_is_empty",
        "9. tolerance_percent_is_15",
    ],
)
def test_split_volume(
    actual_volume: Decimal, plans: list, tolerance_percent: Decimal, expected: list
) -> None:
    assert split_volume(actual_volume, plans, tolerance_percent) == expected


@pytest.mark.parametrize(
    "actual_volume, plans, tolerance_percent",
    [
        # 1. Ненулевой факт, пустой список планов
        (Decimal(10), [], Decimal(10)),
        # 2. Отрицательный факт
        (Decimal(-10), [ContractPlan(1, Decimal(10))], Decimal(10)),
        # 3. Отрицательный план
        (Decimal(10), [ContractPlan(1, Decimal(-10))], Decimal(10)),
        # 3. Отрицательный допуск
        (Decimal(10), [ContractPlan(1, Decimal(10))], Decimal(-10)),
    ],
    ids=[
        "1. fact_above_zero_plan_is_empty",
        "2. fact_is_negative",
        "3. plan_is_negative",
        "4. tolerance_percent_is_negative",
    ],
)
def test_split_volume_invalid_inputs_raise_error(
    actual_volume: Decimal, plans: list[ContractPlan], tolerance_percent: Decimal
) -> None:
    with pytest.raises(ValueError):
        split_volume(actual_volume, plans, tolerance_percent)

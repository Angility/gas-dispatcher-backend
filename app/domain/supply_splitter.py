from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal

from app.domain.constants import PRECISION, ROUNDING_MODE
from app.domain.volume_splitter import Allocation


@dataclass(frozen=True)
class SupplyPlan:
    contract_id: int
    supply_id: int
    allocation_ratio: Decimal


@dataclass(frozen=True)
class SupplyAllocation:
    contract_id: int
    supply_id: int
    allocated_volume: Decimal


def split_volume_by_supply(
    allocation: list[Allocation], supplies: list[SupplyPlan]
) -> list[SupplyAllocation]:
    """
    Распределяет фактический объем потребленного по договору газа пропорционально его поставкам.

    Args:
        allocation : Перечень договоров и объема распределенного на этот договор
        supplies : Перечень поставок по договорам и процент распределения газа

    Returns:
        Список договоров с распределенным по поставкам объемом. (SupplyAllocation)

    Raises:
        ValueError: Сумма процентов распределения по отдельному договору не равна 100;

    Example:
        >>> split_volume_by_supply(
        ...     [Allocation(1, Decimal('100'), Decimal('110')), Allocation(2, Decimal('200'), Decimal('220'))],
        ...     [SupplyPlan(1, 1, Decimal('50')), SupplyPlan(1, 2, Decimal('50')), SupplyPlan(2, 1, Decimal('40')), SupplyPlan(2, 2, Decimal('60'))]
        ... )
        [SupplyAllocation(contract_id=1, supply_id=1, allocated_volume=Decimal('55.000')), SupplyAllocation(contract_id=1, supply_id=2, allocated_volume=Decimal('55.000')), SupplyAllocation(contract_id=2, supply_id=1, allocated_volume=Decimal('88.000')), SupplyAllocation(contract_id=2, supply_id=2, allocated_volume=Decimal('132.000'))]

        >>> split_volume_by_supply(
        ...     [Allocation(1, Decimal('100'), Decimal('110'))],
        ...     [SupplyPlan(1, 1, Decimal('50')), SupplyPlan(1, 2, Decimal('10'))]
        ... )
        Traceback (most recent call last):
            ...
        ValueError: [!] Сумма allocation_ratio для договора 1 равна 60, ожидалось 100 (±0.001)
    """

    totals_by_contract: dict[int, Decimal] = defaultdict(Decimal)
    supplies_by_contract: dict[int, list[SupplyPlan]] = defaultdict(list)

    for supply_plan in supplies:
        if not (Decimal(0) <= supply_plan.allocation_ratio <= Decimal(100)):
            raise ValueError(
                f"[!] allocation_ratio для договора {supply_plan.contract_id} равна {supply_plan.allocation_ratio}!"
            )

        totals_by_contract[supply_plan.contract_id] += supply_plan.allocation_ratio
        supplies_by_contract[supply_plan.contract_id].append(supply_plan)

    for contract_id, total in totals_by_contract.items():
        if not (abs(total - 100) <= Decimal("0.001")):
            raise ValueError(
                f"[!] Сумма allocation_ratio для договора {contract_id} равна {total}, ожидалось 100 (±0.001)"
            )

    result: list[SupplyAllocation] = []

    for current_contract in allocation:
        contract_supplies = supplies_by_contract.get(current_contract.contract_id)
        if not contract_supplies:
            raise ValueError(
                f"[!] Нет поставок для договора {current_contract.contract_id}"
            )

        remaining_actual_volume = current_contract.allocated_volume
        last_index = len(contract_supplies) - 1

        for i, supply in enumerate(contract_supplies):
            if i == last_index:
                if remaining_actual_volume < 0:
                    raise ValueError(
                        f"Отрицательный остаток ({remaining_actual_volume}) при распределении объема "
                        f"{current_contract.allocated_volume} по поставкам договора {current_contract.contract_id}"
                    )
                allocated = remaining_actual_volume
            else:
                allocated = (
                    current_contract.allocated_volume
                    * (supply.allocation_ratio / Decimal(100))
                ).quantize(PRECISION, rounding=ROUNDING_MODE)

            remaining_actual_volume -= allocated

            result.append(
                SupplyAllocation(
                    contract_id=supply.contract_id,
                    supply_id=supply.supply_id,
                    allocated_volume=allocated,
                )
            )

    return result

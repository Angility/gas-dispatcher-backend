from dataclasses import dataclass
from decimal import Decimal

from app.domain.overrun_calculator import calculate_threshold


@dataclass(frozen=True)
class ContractPlan:
    contract_id: int
    plan_volume: Decimal


@dataclass(frozen=True)
class Allocation:
    contract_id: int
    plan_volume: Decimal
    allocated_volume: Decimal


def split_volume(
    actual_volume: Decimal, plans: list[ContractPlan], tolerance_percent: Decimal
) -> list[Allocation]:
    """
    Распределяет фактический объем потребленного газа по списку договоров.

    Для каждого промежуточного договора вычисляется пороговый объем через
    `calculate_threshold(plan.plan_volume, tolerance_percent)`, после чего
    выделяется минимум из оставшегося нераспределенного объема и порога.
    Весь оставшийся объем (включая возможный перебор) относится на последний
    договор в списке.

    Args:
        actual_volume : Текущий нераспределенный объем (Факт)
        plans : Список объектов ContractPlan (Договоры)
        tolerance_percent: Decimal (допустимый процент перебора)

    Returns:
        Список договоров с распределенным объемом. (Allocation)

    Raises:
        ValueError: Если tolerance_percent отрицательный.
        ValueError: Если список планов пуст при ненулевом фактическом объеме.
        ValueError: Если фактический или любой из плановых объемов отрицательный.

    Example:
        >>> split_volume(Decimal("0"),[ContractPlan(1,Decimal(100)), ContractPlan(2,Decimal(50))], Decimal(10))
        [Allocation(contract_id=1, plan_volume=Decimal('100'), allocated_volume=Decimal('0')), Allocation(contract_id=2, plan_volume=Decimal('50'), allocated_volume=Decimal('0'))]

        >>> split_volume(Decimal(150),[ContractPlan(1,Decimal(100)), ContractPlan(2,Decimal(50))], Decimal(10))
        [Allocation(contract_id=1, plan_volume=Decimal('100'), allocated_volume=Decimal('110.000')), Allocation(contract_id=2, plan_volume=Decimal('50'), allocated_volume=Decimal('40.000'))]

        >>> split_volume(Decimal(200),[ContractPlan(1,Decimal(100)), ContractPlan(2,Decimal(50))], Decimal(10))
        [Allocation(contract_id=1, plan_volume=Decimal('100'), allocated_volume=Decimal('110.000')), Allocation(contract_id=2, plan_volume=Decimal('50'), allocated_volume=Decimal('90.000'))]

        >>> split_volume(Decimal(-10), [ContractPlan(1,Decimal(10))], Decimal(10))
        Traceback (most recent call last):
            ...
        ValueError: [!] Фактический объем не может быть отрицательным!
    """
    if tolerance_percent < Decimal(0):
        raise ValueError(f"[!] Допуск не может быть отрицательным: {tolerance_percent}")

    if not plans and actual_volume > Decimal(0):
        raise ValueError("[!] Отсутствует плановый объем при ненулевом факте!")

    if actual_volume < Decimal(0):
        raise ValueError("[!] Фактический объем не может быть отрицательным!")

    if any(plan.plan_volume < Decimal(0) for plan in plans):
        raise ValueError("[!] Плановый объем договора не может быть отрицательным!")

    remaining_actual_volume = actual_volume
    result: list[Allocation] = []

    last_index = len(plans) - 1
    for i, plan in enumerate(plans):
        if i == last_index:
            allocated = remaining_actual_volume
        else:
            threshold = calculate_threshold(plan.plan_volume, tolerance_percent)
            allocated = min(remaining_actual_volume, threshold)

        remaining_actual_volume -= allocated
        result.append(
            Allocation(
                contract_id=plan.contract_id,
                plan_volume=plan.plan_volume,
                allocated_volume=allocated,
            )
        )

    return result

from decimal import Decimal

from app.domain.constants import PRECISION, ROUNDING_MODE


def calculate_threshold(planned: Decimal, tolerance_percent: Decimal) -> Decimal:
    multiplier = Decimal(1) + tolerance_percent / Decimal(100)
    return (planned * multiplier).quantize(PRECISION, rounding=ROUNDING_MODE)


def calculate_overrun(
    planned: Decimal,
    actual: Decimal,
    tolerance_percent: Decimal,
) -> Decimal:
    """
    Рассчитывает объем перебора газа сверх допустимого порога по договору.
    Порог рассчитывается как `planned * (1 + tolerance_percent / 100)`
    и округляется до 3 знаков после запятой (ROUND_HALF_UP) до сравнения с фактом.

    Args:
        planned : Текущий плановый объем потребления (План)
        actual : Фактический объем, выделенный на договор (Факт)
        tolerance_percent: Допустимое превышение факта над планом (Допуск), при котором не считается перебор.
            tolerance_percent = 10 означает что если Факт не превышает
            План более чем на 10% (то есть не более 110% от Плана) перебор не начисляется

    Returns:
        Значение перебора, округленное до 3 знаков после запятой (Decimal('0.000'),
        если фактический объем не превышает порог).

    Raises:
        ValueError: Если planned, actual или tolerance_percent меньше нуля.

    Example:
        >>> calculate_overrun(Decimal("100"),Decimal("105"),Decimal("10"))
        Decimal('0.000')

        >>> calculate_overrun(Decimal("100"),Decimal("115"),Decimal("10"))
        Decimal('5.000')

        >>> calculate_overrun(Decimal("33.333"),Decimal("40"),Decimal("10"))
        Decimal('3.334')

        >>> calculate_overrun(Decimal("-100"),Decimal("100"),Decimal("10"))
        Traceback (most recent call last):
            ...
        ValueError: [!] План, Факт или допустимое отклонение не может быть отрицательным!
    """

    if planned < Decimal(0) or actual < Decimal(0) or tolerance_percent < Decimal(0):
        raise ValueError(
            "[!] План, Факт или допустимое отклонение не может быть отрицательным!"
        )

    threshold = calculate_threshold(planned, tolerance_percent)

    if actual <= threshold:
        return Decimal(0).quantize(PRECISION)

    return (actual - threshold).quantize(PRECISION, rounding=ROUNDING_MODE)

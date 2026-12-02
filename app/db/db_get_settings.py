from decimal import Decimal, InvalidOperation

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .app_setting import AppSetting


async def get_setting_decimal(session: AsyncSession, key: str) -> Decimal:
    """Читает числовую настройку (Decimal) из таблицы app_setting.

    Raises:
        ValueError: Если ключ не найден в БД или значение нельзя преобразовать в Decimal.
    """
    stmt = select(AppSetting).where(AppSetting.key == key)
    result = await session.execute(stmt)
    setting = result.scalar_one_or_none()

    if setting is None:
        raise ValueError(f"[!] Настройка '{key}' не найдена в БД")

    try:
        value = Decimal(setting.value)
    except (InvalidOperation, TypeError) as exc:
        raise ValueError(
            f"[!] Некорректное числовое значение настройки '{key}': {setting.value!r}"
        ) from exc

    if not value.is_finite():
        raise ValueError(
            f"[!] Недопустимое значение настройки '{key}': {setting.value!r}"
        )

    return value

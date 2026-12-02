from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.db import AppSetting, get_setting_decimal


def _make_mock_session(setting: AppSetting | None) -> AsyncMock:
    """Создает мок AsyncSession, возвращающий переданный объект AppSetting."""
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = setting

    session = AsyncMock()
    session.execute.return_value = mock_result
    return session


@pytest.mark.asyncio
async def test_get_setting_decimal_valid() -> None:
    session = _make_mock_session(
        AppSetting(key="overrun_tolerance_percent", value="10")
    )
    result = await get_setting_decimal(session, "overrun_tolerance_percent")
    assert result == Decimal(10)


@pytest.mark.asyncio
async def test_get_setting_decimal_missing_key_raises() -> None:
    session = _make_mock_session(None)
    with pytest.raises(ValueError) as exc_info:
        await get_setting_decimal(session, "unknown_key")

    assert str(exc_info.value) == "[!] Настройка 'unknown_key' не найдена в БД"


@pytest.mark.asyncio
@pytest.mark.parametrize("bad_value", ["not_a_number", ""])
async def test_get_setting_decimal_invalid_value_raises(bad_value: str) -> None:
    session = _make_mock_session(
        AppSetting(key="overrun_tolerance_percent", value=bad_value)
    )
    with pytest.raises(ValueError) as exc_info:
        await get_setting_decimal(session, "overrun_tolerance_percent")

    assert (
        str(exc_info.value)
        == f"[!] Некорректное числовое значение настройки 'overrun_tolerance_percent': {bad_value!r}"
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("non_finite_value", ["NaN", "Infinity", "-Infinity"])
async def test_get_setting_decimal_non_finite_value_raises(
    non_finite_value: str,
) -> None:
    session = _make_mock_session(
        AppSetting(key="overrun_tolerance_percent", value=non_finite_value)
    )
    with pytest.raises(ValueError) as exc_info:
        await get_setting_decimal(session, "overrun_tolerance_percent")

    assert (
        str(exc_info.value)
        == f"[!] Недопустимое значение настройки 'overrun_tolerance_percent': {non_finite_value!r}"
    )

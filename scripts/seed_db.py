# scripts/seed_db.py
import asyncio
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import select

from app.db import (
    GRS,
    AllocatedPlan,
    AllocatedSupply,
    AppSetting,
    Consumer,
    Contract,
    ContractPriority,
    DailyLedger,
    Equipment,
    Gate,
    Role,
    Supply,
    User,
)
from app.db.session import async_session_factory


# ---------- ХЕЛПЕРЫ ----------
async def get_or_create(session, model, defaults=None, **filters):
    """Возвращает существующую запись или создаёт новую."""
    stmt = select(model).filter_by(**filters)
    result = await session.execute(stmt)
    obj = result.scalar_one_or_none()
    if obj:
        return obj, False
    obj = model(**{**filters, **(defaults or {})})
    session.add(obj)
    await session.flush()
    return obj, True


async def seed_database():
    print("🌱 Начинаем заполнение БД тестовыми данными...")

    async with async_session_factory() as session:
        # 1. Роли
        admin_role, _ = await get_or_create(
            session, Role, name="admin", defaults={"description": "Администратор"}
        )
        dispatcher_role, _ = await get_or_create(
            session, Role, name="dispatcher", defaults={"description": "Диспетчер"}
        )
        _viewer_role, _ = await get_or_create(
            session, Role, name="viewer", defaults={"description": "Только просмотр"}
        )

        # 2. Пользователи
        _admin_user, _ = await get_or_create(
            session,
            User,
            login="admin",
            defaults={
                "name": "Системный Админ",
                "email": "admin@example.com",
                "password_hash": "fake_hash",
                "salt": "fake_salt",
                "id_role": admin_role.id,
            },
        )
        _dispatcher_user, _ = await get_or_create(
            session,
            User,
            login="dispatcher",
            defaults={
                "name": "Иван Диспетчеров",
                "email": "dispatcher@example.com",
                "password_hash": "fake_hash",
                "salt": "fake_salt",
                "id_role": dispatcher_role.id,
            },
        )

        # 3. ГРС (2 штуки)
        grs1, _ = await get_or_create(
            session, GRS, ais_code="GRS001", defaults={"name": "ГРС Северная"}
        )
        grs2, _ = await get_or_create(
            session, GRS, ais_code="GRS002", defaults={"name": "ГРС Южная"}
        )

        # 4. Выходы ГРС (3 штуки)
        gate1, _ = await get_or_create(
            session,
            Gate,
            ais_code="GATE001",
            defaults={"name": "Выход №1", "id_grs": grs1.id},
        )
        gate2, _ = await get_or_create(
            session,
            Gate,
            ais_code="GATE002",
            defaults={"name": "Выход №2", "id_grs": grs1.id},
        )
        gate3, _ = await get_or_create(
            session,
            Gate,
            ais_code="GATE003",
            defaults={"name": "Выход №1 (Юг)", "id_grs": grs2.id},
        )

        # 5. Потребители (2 штуки)
        consumer1, _ = await get_or_create(
            session, Consumer, ais_code="CONS001", defaults={"name": "ООО ТестГаз"}
        )
        consumer2, _ = await get_or_create(
            session, Consumer, ais_code="CONS002", defaults={"name": "АО Металлург"}
        )

        # 6. Договоры (4 штуки)
        contract1, _ = await get_or_create(
            session,
            Contract,
            ais_code="CTR001",
            defaults={"name": "ДОГ-2026-001", "id_consumer": consumer1.id},
        )
        contract2, _ = await get_or_create(
            session,
            Contract,
            ais_code="CTR002",
            defaults={"name": "ДОГ-2026-002", "id_consumer": consumer1.id},
        )
        contract3, _ = await get_or_create(
            session,
            Contract,
            ais_code="CTR003",
            defaults={"name": "ДОГ-2026-003", "id_consumer": consumer2.id},
        )
        contract4, _ = await get_or_create(
            session,
            Contract,
            ais_code="CTR004",
            defaults={"name": "ДОГ-2026-004", "id_consumer": consumer2.id},
        )

        # 7. Оборудование (3 узла с разными сценариями)
        # EQ001: 1 договор (простой случай)
        eq1, _ = await get_or_create(
            session,
            Equipment,
            ais_code="EQ001",
            defaults={
                "name": "УУ №1 (1 договор)",
                "id_gate": gate1.id,
                "id_consumer": consumer1.id,
            },
        )
        # EQ002: 2 договора (тест каскада основной+доп)
        eq2, _ = await get_or_create(
            session,
            Equipment,
            ais_code="EQ002",
            defaults={
                "name": "УУ №2 (2 договора)",
                "id_gate": gate2.id,
                "id_consumer": consumer1.id,
            },
        )
        # EQ003: 3 договора (тест каскада с несколькими доп.)
        eq3, _ = await get_or_create(
            session,
            Equipment,
            ais_code="EQ003",
            defaults={
                "name": "УУ №3 (3 договора)",
                "id_gate": gate3.id,
                "id_consumer": consumer2.id,
            },
        )

        # 8. Приоритеты договоров на оборудовании
        await get_or_create(
            session,
            ContractPriority,
            id_equipment=eq1.id,
            id_contract=contract1.id,
            defaults={"priority": 0, "is_primary": True},
        )
        await get_or_create(
            session,
            ContractPriority,
            id_equipment=eq2.id,
            id_contract=contract1.id,
            defaults={"priority": 0, "is_primary": True},
        )
        await get_or_create(
            session,
            ContractPriority,
            id_equipment=eq2.id,
            id_contract=contract2.id,
            defaults={"priority": 1, "is_primary": False},
        )
        await get_or_create(
            session,
            ContractPriority,
            id_equipment=eq3.id,
            id_contract=contract3.id,
            defaults={"priority": 0, "is_primary": True},
        )
        await get_or_create(
            session,
            ContractPriority,
            id_equipment=eq3.id,
            id_contract=contract4.id,
            defaults={"priority": 1, "is_primary": False},
        )
        await get_or_create(
            session,
            ContractPriority,
            id_equipment=eq3.id,
            id_contract=contract1.id,
            defaults={"priority": 2, "is_primary": False},
        )

        # 9. Планы на 7 дней
        today = date.today()
        plan_data = [
            (eq1, contract1, Decimal("100.000")),
            (eq2, contract1, Decimal("80.000")),
            (eq2, contract2, Decimal("120.000")),
            (eq3, contract3, Decimal("200.000")),
            (eq3, contract4, Decimal("150.000")),
            (eq3, contract1, Decimal("50.000")),
        ]
        for i in range(7):
            day = today + timedelta(days=i)
            for eq, ctr, vol in plan_data:
                await get_or_create(
                    session,
                    AllocatedPlan,
                    period=day,
                    id_equipment=eq.id,
                    id_contract=ctr.id,
                    defaults={"planned_volume": vol},
                )

        # 10. Факты за 3 дня (для проверки распределения)
        fact_data = [
            (today, eq1.id, Decimal("95.000")),
            (
                today,
                eq2.id,
                Decimal("160.000"),
            ),  # Каскад (политика A): 88 в CTR001 + 72 в CTR002
            (today, eq3.id, Decimal("320.000")),  # Каскад (политика A): 220 + 100 + 0
            (today + timedelta(days=1), eq1.id, Decimal("100.000")),
            (today + timedelta(days=1), eq2.id, Decimal("200.000")),
        ]
        for day, eq_id, vol in fact_data:
            await get_or_create(
                session,
                DailyLedger,
                period=day,
                id_equipment=eq_id,
                defaults={"actual_volume": vol},
            )

        # 11. Настройка (1 штука)
        await get_or_create(
            session,
            AppSetting,
            key="overrun_tolerance_percent",
            defaults={
                "value": "10",
                "description": "Допустимый процент перебора по договору",
            },
        )

        # 12. Поставки (3 штуки) и распределение по договорам (в процентах 0-100)
        supply1, _ = await get_or_create(
            session, Supply, ais_code="SUP001", defaults={"name": "Поставка Газпром №1"}
        )
        supply2, _ = await get_or_create(
            session, Supply, ais_code="SUP002", defaults={"name": "Поставка Новатэк №2"}
        )
        supply3, _ = await get_or_create(
            session,
            Supply,
            ais_code="SUP003",
            defaults={"name": "Поставка Резерв №3 (приостановлена)"},
        )

        allocated_supplies_data = [
            # CTR001: 100% на одну поставку
            (contract1, supply1, Decimal("100.000")),
            # CTR002: деление 60% / 40%
            (contract2, supply1, Decimal("60.000")),
            (contract2, supply2, Decimal("40.000")),
            # CTR003: деление 75% / 25%
            (contract3, supply1, Decimal("75.000")),
            (contract3, supply2, Decimal("25.000")),
            # CTR004: кейс с приостановленной поставкой (100% и 0%)
            (contract4, supply2, Decimal("100.000")),
            (contract4, supply3, Decimal("0.000")),
        ]
        for ctr, sup, ratio in allocated_supplies_data:
            await get_or_create(
                session,
                AllocatedSupply,
                id_contract=ctr.id,
                id_supply=sup.id,
                defaults={"allocation_ratio": ratio},
            )

        await session.commit()
        print("✅ База данных успешно заполнена!")
        print("   Настроек приложения: 1")
        print("   ГРС: 2 | Выходов: 3 | Потребителей: 2")
        print("   Договоров: 4 | Поставок: 3 | Распределений по поставкам: 7")
        print(f"   Оборудования: 3 | Приоритетов: 6 | Планов: {6 * 7}")
        print(f"   Фактов: {len(fact_data)}")


if __name__ == "__main__":
    try:
        asyncio.run(seed_database())
    except (RuntimeError, OSError, ValueError) as e:
        print(f"❌ Ошибка при заполнении БД: {e}")
        import traceback

        traceback.print_exc()

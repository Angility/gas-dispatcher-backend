from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey, Index, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models import Base

if TYPE_CHECKING:
    from .contract import Contract
    from .equipment import Equipment


class AllocatedPlan(Base):
    __tablename__ = "allocated_plan"
    __table_args__ = (
        UniqueConstraint(
            "id_equipment", "id_contract", "period", name="uq_equipment_contract_period"
        ),
        # Составной индекс для ускорения JOIN с daily_ledger
        Index("idx_plan_equipment_period", "id_equipment", "period"),
        {"comment": "Плановый объем потребления газа за период"},
    )

    id: Mapped[int] = mapped_column(primary_key=True, comment="Суррогатный ключ")
    period: Mapped[date] = mapped_column(Date, comment="Сутки")
    planned_volume: Mapped[Decimal] = mapped_column(
        Numeric(precision=12, scale=3), comment="Плановый объем"
    )

    id_equipment: Mapped[int] = mapped_column(
        ForeignKey("equipment.id"), comment="Ссылка на Оборудование"
    )
    id_contract: Mapped[int] = mapped_column(
        ForeignKey("contract.id"), comment="Ссылка на Договор"
    )

    equipment: Mapped["Equipment"] = relationship(back_populates="allocated_plans")
    contract: Mapped["Contract"] = relationship(back_populates="allocated_plans")

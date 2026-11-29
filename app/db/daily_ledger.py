from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey, Index, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models import Base

if TYPE_CHECKING:
    from .comment import Comment
    from .equipment import Equipment


class DailyLedger(Base):
    __tablename__ = "daily_ledger"
    __table_args__ = (
        UniqueConstraint("id_equipment", "period", name="uq_ledger_equipment_period"),
        # Составной индекс для ускорения JOIN с allocated_plan
        Index("idx_ledger_equipment_period", "id_equipment", "period"),
        {"comment": "Суточное потребление"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    period: Mapped[date] = mapped_column(Date, comment="Сутки")
    actual_volume: Mapped[Decimal] = mapped_column(
        Numeric(precision=12, scale=3), nullable=True, comment="Фактический объем"
    )

    id_equipment: Mapped[int] = mapped_column(
        ForeignKey("equipment.id"), comment="Ссылка на оборудование"
    )

    equipment: Mapped["Equipment"] = relationship(back_populates="daily_ledgers")
    comments: Mapped[list["Comment"]] = relationship(back_populates="daily_ledger")

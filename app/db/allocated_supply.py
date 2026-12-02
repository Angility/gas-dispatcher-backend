from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models import Base

if TYPE_CHECKING:
    from .contract import Contract
    from .supply import Supply


class AllocatedSupply(Base):
    __tablename__ = "allocated_supply"
    __table_args__ = (
        UniqueConstraint("id_supply", "id_contract", name="uq_supply_contract"),
        {"comment": "Распределение поставок по договорам (связка Many-to-Many)"},
    )

    id: Mapped[int] = mapped_column(primary_key=True, comment="Суррогатный ключ")
    allocation_ratio: Mapped[Decimal] = mapped_column(
        Numeric(precision=6, scale=3), comment="Процент распределения 100 (±0.001)"
    )

    id_supply: Mapped[int] = mapped_column(
        ForeignKey("supply.id"), comment="Ссылка на Поставку"
    )
    id_contract: Mapped[int] = mapped_column(
        ForeignKey("contract.id"), comment="Ссылка на Договор"
    )

    supply: Mapped["Supply"] = relationship(back_populates="allocated_supply")
    contract: Mapped["Contract"] = relationship(back_populates="allocated_supply")

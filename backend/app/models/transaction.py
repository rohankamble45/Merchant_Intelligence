from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    CHAR,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Numeric,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.merchant import Merchant


class Transaction(Base):
    __tablename__ = "transactions"
    __table_args__ = (
        CheckConstraint("amount >= 0", name="amount_nonnegative"),
        CheckConstraint(
            "status IN ('SUCCESS', 'FAILED', 'PENDING', 'REFUNDED', "
            "'PARTIALLY_REFUNDED', 'REVERSED', 'UNKNOWN')",
            name="status",
        ),
        CheckConstraint(
            "source_type IN ('synthetic_fixture', 'authorised_import')",
            name="source_type",
        ),
        CheckConstraint(
            "original_transaction_id IS NULL OR original_transaction_id <> id",
            name="not_self_linked",
        ),
        UniqueConstraint("merchant_id", "id", name="uq_transactions_merchant_id"),
        Index("ix_transactions_merchant_occurred_at", "merchant_id", text("occurred_at DESC")),
        Index(
            "ix_transactions_merchant_status_occurred_at",
            "merchant_id",
            "status",
            text("occurred_at DESC"),
        ),
        ForeignKeyConstraint(
            ["merchant_id", "original_transaction_id"],
            ["transactions.merchant_id", "transactions.id"],
            name="fk_transactions_original_same_merchant",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )
    merchant_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("merchants.id"), nullable=False
    )
    source_transaction_id: Mapped[str | None] = mapped_column(String(160))
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2, asdecimal=True), nullable=False)
    currency_code: Mapped[str] = mapped_column(CHAR(3), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    transaction_type: Mapped[str | None] = mapped_column(String(40))
    payment_method: Mapped[str | None] = mapped_column(String(40))
    source_type: Mapped[str] = mapped_column(String(30), nullable=False)
    source_record_reference: Mapped[str | None] = mapped_column(String(200))
    original_transaction_id: Mapped[UUID | None] = mapped_column(PG_UUID(as_uuid=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )

    merchant: Mapped["Merchant"] = relationship(back_populates="transactions")
    original_transaction: Mapped["Transaction | None"] = relationship(
        remote_side=lambda: [Transaction.merchant_id, Transaction.id],
        foreign_keys=lambda: [Transaction.original_transaction_id],
        back_populates="adjustment_transactions",
    )
    adjustment_transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="original_transaction",
        foreign_keys=lambda: [Transaction.original_transaction_id],
    )

"""Create the initial merchant data schema.

Revision ID: 20261219_0001
Revises:
Create Date: 2026-12-19
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "20261219_0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "merchants",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("display_name", sa.String(120), nullable=False),
        sa.Column("business_type", sa.String(60), nullable=False),
        sa.Column("currency_code", sa.CHAR(3), server_default="INR", nullable=False),
        sa.Column("timezone", sa.String(64), server_default="Asia/Kolkata", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name="pk_merchants"),
    )
    op.create_table(
        "expense_categories",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("category_key", sa.String(60), nullable=False),
        sa.Column("category_name", sa.String(100), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("display_order", sa.Integer(), server_default="0", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("display_order >= 0", name="display_order"),
        sa.PrimaryKeyConstraint("id", name="pk_expense_categories"),
        sa.UniqueConstraint("category_key", name="uq_expense_categories_category_key"),
    )
    op.create_table(
        "transactions",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("merchant_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source_transaction_id", sa.String(160), nullable=True),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("amount", sa.Numeric(14, 2), nullable=False),
        sa.Column("currency_code", sa.CHAR(3), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("transaction_type", sa.String(40), nullable=True),
        sa.Column("payment_method", sa.String(40), nullable=True),
        sa.Column("source_type", sa.String(30), nullable=False),
        sa.Column("source_record_reference", sa.String(200), nullable=True),
        sa.Column("original_transaction_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("amount >= 0", name="amount_nonnegative"),
        sa.CheckConstraint(
            "source_type IN ('synthetic_fixture', 'authorised_import')",
            name="source_type",
        ),
        sa.CheckConstraint(
            "status IN ('SUCCESS', 'FAILED', 'PENDING', 'REFUNDED', "
            "'PARTIALLY_REFUNDED', 'REVERSED', 'UNKNOWN')",
            name="status",
        ),
        sa.CheckConstraint(
            "original_transaction_id IS NULL OR original_transaction_id <> id",
            name="not_self_linked",
        ),
        sa.ForeignKeyConstraint(
            ["merchant_id"], ["merchants.id"], name="fk_transactions_merchant_id_merchants"
        ),
        sa.ForeignKeyConstraint(
            ["merchant_id", "original_transaction_id"],
            ["transactions.merchant_id", "transactions.id"],
            name="fk_transactions_original_same_merchant",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_transactions"),
        sa.UniqueConstraint("merchant_id", "id", name="uq_transactions_merchant_id"),
    )
    op.create_index(
        "ix_transactions_merchant_occurred_at",
        "transactions",
        ["merchant_id", sa.text("occurred_at DESC")],
    )
    op.create_index(
        "ix_transactions_merchant_status_occurred_at",
        "transactions",
        ["merchant_id", "status", sa.text("occurred_at DESC")],
    )
    op.create_table(
        "expenses",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("merchant_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("category_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("amount", sa.Numeric(14, 2), nullable=False),
        sa.Column("currency_code", sa.CHAR(3), nullable=False),
        sa.Column("expense_date", sa.Date(), nullable=False),
        sa.Column("description", sa.String(500), nullable=True),
        sa.Column("source_type", sa.String(30), nullable=False),
        sa.Column("idempotency_key", sa.String(100), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("amount > 0", name="amount_positive"),
        sa.CheckConstraint(
            "source_type IN ('merchant_entered', 'synthetic_fixture')",
            name="source_type",
        ),
        sa.ForeignKeyConstraint(
            ["category_id"],
            ["expense_categories.id"],
            name="fk_expenses_category_id_expense_categories",
        ),
        sa.ForeignKeyConstraint(
            ["merchant_id"], ["merchants.id"], name="fk_expenses_merchant_id_merchants"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_expenses"),
    )
    op.create_index(
        "uq_expenses_merchant_idempotency",
        "expenses",
        ["merchant_id", "idempotency_key"],
        unique=True,
        postgresql_where=sa.text("idempotency_key IS NOT NULL"),
    )
    op.create_index(
        "ix_expenses_merchant_expense_date",
        "expenses",
        ["merchant_id", sa.text("expense_date DESC")],
    )
    op.create_index(
        "ix_expenses_merchant_category_date",
        "expenses",
        ["merchant_id", "category_id", "expense_date"],
    )


def downgrade() -> None:
    raise RuntimeError(
        "The initial schema contains financial data and has no destructive downgrade."
    )

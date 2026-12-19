from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Expense, ExpenseCategory, Merchant, Transaction
from app.schemas.analytics import ResolvedPeriod


class MerchantNotFoundError(LookupError):
    """Raised when trusted server context names no persisted merchant."""


class AnalyticsRepository:
    """Tenant-scoped reads used by deterministic analytics services."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def merchant_currency(self, merchant_id: UUID) -> str:
        currency = self._session.scalar(
            select(Merchant.currency_code).where(Merchant.id == merchant_id)
        )
        if currency is None:
            raise MerchantNotFoundError("Merchant context does not identify a known merchant")
        return currency.strip()

    def transactions(self, merchant_id: UUID, period: ResolvedPeriod) -> list[Transaction]:
        statement = (
            select(Transaction)
            .where(
                Transaction.merchant_id == merchant_id,
                Transaction.occurred_at >= period.start_at,
                Transaction.occurred_at < period.end_at,
            )
            .order_by(Transaction.occurred_at, Transaction.id)
        )
        return list(self._session.scalars(statement))

    def transaction_parents(
        self, merchant_id: UUID, transactions: list[Transaction]
    ) -> dict[UUID, Transaction]:
        parent_ids = {
            row.original_transaction_id
            for row in transactions
            if row.original_transaction_id is not None
        }
        if not parent_ids:
            return {}
        statement = select(Transaction).where(
            Transaction.merchant_id == merchant_id,
            Transaction.id.in_(parent_ids),
        )
        return {row.id: row for row in self._session.scalars(statement)}

    def adjustments_for_parents(
        self, merchant_id: UUID, parent_ids: set[UUID]
    ) -> list[Transaction]:
        if not parent_ids:
            return []
        statement = select(Transaction).where(
            Transaction.merchant_id == merchant_id,
            Transaction.original_transaction_id.in_(parent_ids),
            Transaction.transaction_type.in_(("REFUND", "REVERSAL")),
            Transaction.status == "SUCCESS",
        )
        return list(self._session.scalars(statement))

    def expenses(
        self, merchant_id: UUID, period: ResolvedPeriod
    ) -> list[tuple[Expense, ExpenseCategory]]:
        statement = (
            select(Expense, ExpenseCategory)
            .join(ExpenseCategory, Expense.category_id == ExpenseCategory.id)
            .where(
                Expense.merchant_id == merchant_id,
                Expense.expense_date >= period.start_date,
                Expense.expense_date <= period.end_date,
            )
            .order_by(
                Expense.expense_date,
                Expense.created_at,
                Expense.id,
            )
        )
        return [(expense, category) for expense, category in self._session.execute(statement)]

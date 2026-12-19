from datetime import date, datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Expense, ExpenseCategory, Transaction


def list_transactions(
    session: Session,
    merchant_id: UUID,
    *,
    start_at: datetime | None,
    end_at: datetime | None,
    status: str | None,
    transaction_type: str | None,
    limit: int,
    offset: int,
    sort_by: str,
    sort_order: str,
) -> tuple[list[Transaction], int]:
    predicates = [Transaction.merchant_id == merchant_id]
    if start_at is not None:
        predicates.append(Transaction.occurred_at >= start_at)
    if end_at is not None:
        predicates.append(Transaction.occurred_at < end_at)
    if status is not None:
        predicates.append(Transaction.status == status)
    if transaction_type is not None:
        predicates.append(Transaction.transaction_type == transaction_type)

    count = session.scalar(select(func.count()).select_from(Transaction).where(*predicates)) or 0
    sort_column = {
        "occurred_at": Transaction.occurred_at,
        "amount": Transaction.amount,
    }[sort_by]
    primary_order = sort_column.asc() if sort_order == "asc" else sort_column.desc()
    statement = (
        select(Transaction)
        .where(*predicates)
        .order_by(primary_order, Transaction.id.asc())
        .limit(limit)
        .offset(offset)
    )
    return list(session.scalars(statement)), count


def get_transaction(
    session: Session, merchant_id: UUID, transaction_id: UUID
) -> Transaction | None:
    return session.scalar(
        select(Transaction).where(
            Transaction.id == transaction_id,
            Transaction.merchant_id == merchant_id,
        )
    )


def list_expenses(
    session: Session,
    merchant_id: UUID,
    *,
    start_date: date | None,
    end_date: date | None,
    category_id: UUID | None,
    limit: int,
    offset: int,
    sort_by: str,
    sort_order: str,
) -> tuple[list[tuple[Expense, ExpenseCategory]], int]:
    predicates = [Expense.merchant_id == merchant_id]
    if start_date is not None:
        predicates.append(Expense.expense_date >= start_date)
    if end_date is not None:
        predicates.append(Expense.expense_date <= end_date)
    if category_id is not None:
        predicates.append(Expense.category_id == category_id)

    count = session.scalar(select(func.count()).select_from(Expense).where(*predicates)) or 0
    sort_column = {
        "expense_date": Expense.expense_date,
        "created_at": Expense.created_at,
        "amount": Expense.amount,
    }[sort_by]
    primary_order = sort_column.asc() if sort_order == "asc" else sort_column.desc()
    statement = (
        select(Expense, ExpenseCategory)
        .join(ExpenseCategory, Expense.category_id == ExpenseCategory.id)
        .where(*predicates)
        .order_by(primary_order, Expense.id.asc())
        .limit(limit)
        .offset(offset)
    )
    return [(expense, category) for expense, category in session.execute(statement)], count


def get_expense_by_idempotency_key(session: Session, merchant_id: UUID, key: str) -> Expense | None:
    return session.scalar(
        select(Expense).where(
            Expense.merchant_id == merchant_id,
            Expense.idempotency_key == key,
        )
    )


def get_expense_category(
    session: Session, category_id: UUID, *, active_only: bool = True
) -> ExpenseCategory | None:
    statement = select(ExpenseCategory).where(ExpenseCategory.id == category_id)
    if active_only:
        statement = statement.where(ExpenseCategory.is_active.is_(True))
    return session.scalar(statement)


def list_expense_categories(session: Session) -> list[ExpenseCategory]:
    statement = (
        select(ExpenseCategory)
        .where(ExpenseCategory.is_active.is_(True))
        .order_by(
            ExpenseCategory.display_order,
            ExpenseCategory.category_name,
            ExpenseCategory.id,
        )
    )
    return list(session.scalars(statement))

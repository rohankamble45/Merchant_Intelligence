"""Independently reviewed fictional records and expected analytics values."""

from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import UUID
from zoneinfo import ZoneInfo

from app.models import Expense, ExpenseCategory, Merchant, Transaction

MA = UUID("00000000-0000-4000-8000-000000001001")
MB = UUID("00000000-0000-4000-8000-000000001002")
SUPPLIES = UUID("00000000-0000-4000-8000-000000002011")
RENT = UUID("00000000-0000-4000-8000-000000002012")
UTILITIES = UUID("00000000-0000-4000-8000-000000002013")


def _uuid(value: int, prefix: str = "10000000") -> UUID:
    return UUID(f"{prefix}-0000-4000-8000-{value:012d}")


def _instant(year: int, month: int, day: int, hour: int = 12, minute: int = 0) -> datetime:
    local = datetime(year, month, day, hour, minute, tzinfo=ZoneInfo("Asia/Kolkata"))
    return local.astimezone(UTC)


def _transaction(
    id: UUID,
    merchant_id: UUID,
    when: datetime,
    amount: str,
    status: str = "SUCCESS",
    kind: str = "INCOMING",
    parent_id: UUID | None = None,
) -> Transaction:
    return Transaction(
        id=id,
        merchant_id=merchant_id,
        occurred_at=when,
        amount=Decimal(amount),
        currency_code="INR",
        status=status,
        transaction_type=kind,
        original_transaction_id=parent_id,
        source_type="synthetic_fixture",
    )


def _expense(id: UUID, merchant_id: UUID, category_id: UUID, when: date, amount: str) -> Expense:
    return Expense(
        id=id,
        merchant_id=merchant_id,
        category_id=category_id,
        amount=Decimal(amount),
        currency_code="INR",
        expense_date=when,
        source_type="synthetic_fixture",
    )


def records():
    merchants = [
        Merchant(id=MA, display_name="Synthetic Chai Corner", business_type="retail"),
        Merchant(id=MB, display_name="Synthetic Book Stall", business_type="retail"),
    ]
    categories = [
        ExpenseCategory(
            id=SUPPLIES,
            category_key="SUPPLIES",
            category_name="Supplies",
            display_order=20,
        ),
        ExpenseCategory(id=RENT, category_key="RENT", category_name="Rent", display_order=10),
        ExpenseCategory(
            id=UTILITIES, category_key="UTILITIES", category_name="Utilities", display_order=30
        ),
    ]
    tx = [
        _transaction(_uuid(1), MA, _instant(2026, 1, 5), "1000.00"),
        _transaction(_uuid(2), MA, _instant(2026, 1, 20), "2500.00"),
        _transaction(_uuid(3), MA, _instant(2026, 1, 25), "900.00", "FAILED"),
        _transaction(_uuid(4), MA, _instant(2026, 1, 31, 23, 59), "700.00", "PENDING"),
        _transaction(
            _uuid(5), MA, _instant(2026, 2, 2, 8), "300.00", kind="REFUND", parent_id=_uuid(2)
        ),
        _transaction(_uuid(6), MA, _instant(2026, 2, 5, 11), "1200.00"),
        _transaction(
            _uuid(7), MA, _instant(2026, 2, 10, 14), "400.00", kind="REVERSAL", parent_id=_uuid(1)
        ),
        _transaction(_uuid(8), MA, _instant(2026, 2, 28, 23, 59), "800.00"),
        _transaction(_uuid(9), MA, _instant(2026, 3, 1), "50.00"),
        _transaction(_uuid(1, "20000000"), MB, _instant(2026, 1, 10), "4000.00"),
        _transaction(_uuid(2, "20000000"), MB, _instant(2026, 2, 15), "3000.00"),
    ]
    expenses = [
        _expense(_uuid(1, "30000000"), MA, SUPPLIES, date(2026, 1, 6), "200.00"),
        _expense(_uuid(2, "30000000"), MA, RENT, date(2026, 1, 15), "500.00"),
        _expense(_uuid(3, "30000000"), MA, UTILITIES, date(2026, 2, 5), "150.00"),
        _expense(_uuid(4, "30000000"), MA, SUPPLIES, date(2026, 2, 12), "250.00"),
        _expense(_uuid(1, "40000000"), MB, RENT, date(2026, 1, 10), "1000.00"),
        _expense(_uuid(2, "40000000"), MB, SUPPLIES, date(2026, 2, 16), "300.00"),
    ]
    return [*merchants, *categories, *tx, *expenses]


EXPECTED = {
    "a_january": (Decimal("3500.00"), Decimal("0.00"), Decimal("0.00"), Decimal("3500.00"), 2),
    "a_february": (Decimal("2000.00"), Decimal("300.00"), Decimal("400.00"), Decimal("1300.00"), 2),
    "b_january": (Decimal("4000.00"), Decimal("0.00"), Decimal("0.00"), Decimal("4000.00"), 1),
    "a_january_expenses": Decimal("700.00"),
    "a_february_expenses": Decimal("400.00"),
    "b_january_expenses": Decimal("1000.00"),
}

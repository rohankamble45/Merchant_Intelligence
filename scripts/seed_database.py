from datetime import date, datetime
from decimal import Decimal
from uuid import UUID
from zoneinfo import ZoneInfo

from app.db.session import build_session_factory
from app.models import Expense, ExpenseCategory, Merchant, Transaction
from sqlalchemy import select

MERCHANTS = (
    (
        UUID("00000000-0000-4000-8000-000000000001"),
        "Synthetic Chai Corner",
        "food_beverage",
    ),
    (UUID("00000000-0000-4000-8000-000000000002"), "Synthetic Book Stall", "retail"),
)
CATEGORIES = (
    (UUID("00000000-0000-4000-8000-000000000101"), "CAT-RENT", "Rent", 10),
    (UUID("00000000-0000-4000-8000-000000000102"), "CAT-SUPPLY", "Supplies", 20),
    (UUID("00000000-0000-4000-8000-000000000103"), "CAT-UTIL", "Utilities", 30),
    (UUID("00000000-0000-4000-8000-000000000104"), "CAT-OTHER", "Other", 40),
)

DEMO_TZ = ZoneInfo("Asia/Kolkata")
DEMO_TRANSACTIONS = (
    # Synthetic Chai Corner: a small food-and-beverage merchant with normal
    # successful payments plus failed, pending, refund, and reversal events.
    ("00000000-0000-4000-8000-000000001001", "00000000-0000-4000-8000-000000000001", "2026-12-01 09:15", "1250.00", "SUCCESS", "INCOMING", "UPI", None),
    ("00000000-0000-4000-8000-000000001002", "00000000-0000-4000-8000-000000000001", "2026-12-02 13:40", "780.00", "SUCCESS", "INCOMING", "UPI", None),
    ("00000000-0000-4000-8000-000000001003", "00000000-0000-4000-8000-000000000001", "2026-12-03 18:05", "2100.00", "SUCCESS", "INCOMING", "CARD", None),
    ("00000000-0000-4000-8000-000000001004", "00000000-0000-4000-8000-000000000001", "2026-12-05 11:20", "450.00", "FAILED", "INCOMING", "UPI", None),
    ("00000000-0000-4000-8000-000000001005", "00000000-0000-4000-8000-000000000001", "2026-12-07 16:30", "920.00", "SUCCESS", "INCOMING", "UPI", None),
    ("00000000-0000-4000-8000-000000001006", "00000000-0000-4000-8000-000000000001", "2026-12-10 10:45", "1500.00", "SUCCESS", "INCOMING", "UPI", None),
    ("00000000-0000-4000-8000-000000001007", "00000000-0000-4000-8000-000000000001", "2026-12-12 14:10", "300.00", "REFUNDED", "REFUND", "UPI", "00000000-0000-4000-8000-000000001006"),
    ("00000000-0000-4000-8000-000000001008", "00000000-0000-4000-8000-000000000001", "2026-12-14 17:20", "680.00", "PENDING", "INCOMING", "UPI", None),
    ("00000000-0000-4000-8000-000000001009", "00000000-0000-4000-8000-000000000001", "2026-12-16 12:35", "1120.00", "SUCCESS", "INCOMING", "UPI", None),
    ("00000000-0000-4000-8000-000000001010", "00000000-0000-4000-8000-000000000001", "2026-12-18 09:50", "250.00", "REVERSED", "REVERSAL", "UPI", "00000000-0000-4000-8000-000000001001"),
    ("00000000-0000-4000-8000-000000001011", "00000000-0000-4000-8000-000000000001", "2026-12-19 11:00", "890.00", "SUCCESS", "INCOMING", "UPI", None),
    # Synthetic Book Stall: a second merchant used to demonstrate isolation.
    ("00000000-0000-4000-8000-000000002001", "00000000-0000-4000-8000-000000000002", "2026-12-02 10:10", "2400.00", "SUCCESS", "INCOMING", "UPI", None),
    ("00000000-0000-4000-8000-000000002002", "00000000-0000-4000-8000-000000000002", "2026-12-06 15:25", "1750.00", "SUCCESS", "INCOMING", "CARD", None),
    ("00000000-0000-4000-8000-000000002003", "00000000-0000-4000-8000-000000000002", "2026-12-11 12:05", "990.00", "SUCCESS", "INCOMING", "UPI", None),
    ("00000000-0000-4000-8000-000000002004", "00000000-0000-4000-8000-000000000002", "2026-12-17 16:45", "500.00", "FAILED", "INCOMING", "UPI", None),
)

DEMO_EXPENSES = (
    ("00000000-0000-4000-8000-000000003001", "00000000-0000-4000-8000-000000000001", "00000000-0000-4000-8000-000000000102", "2026-12-01", "420.00", "Tea leaves and milk stock"),
    ("00000000-0000-4000-8000-000000003002", "00000000-0000-4000-8000-000000000001", "00000000-0000-4000-8000-000000000101", "2026-12-05", "1200.00", "December shop rent"),
    ("00000000-0000-4000-8000-000000003003", "00000000-0000-4000-8000-000000000001", "00000000-0000-4000-8000-000000000103", "2026-12-09", "350.00", "Electricity bill"),
    ("00000000-0000-4000-8000-000000003004", "00000000-0000-4000-8000-000000000001", "00000000-0000-4000-8000-000000000102", "2026-12-15", "650.00", "Paper cups and packaging"),
    ("00000000-0000-4000-8000-000000003005", "00000000-0000-4000-8000-000000000002", "00000000-0000-4000-8000-000000000101", "2026-12-05", "1500.00", "December stall rent"),
    ("00000000-0000-4000-8000-000000003006", "00000000-0000-4000-8000-000000000002", "00000000-0000-4000-8000-000000000102", "2026-12-08", "900.00", "New book inventory"),
    ("00000000-0000-4000-8000-000000003007", "00000000-0000-4000-8000-000000000002", "00000000-0000-4000-8000-000000000104", "2026-12-13", "180.00", "Delivery supplies"),
)


def _demo_datetime(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%d %H:%M").replace(tzinfo=DEMO_TZ)


def seed() -> None:
    factory = build_session_factory()
    with factory.begin() as session:
        for merchant_id, display_name, business_type in MERCHANTS:
            merchant = session.get(Merchant, merchant_id)
            if merchant is None:
                session.add(
                    Merchant(
                        id=merchant_id,
                        display_name=display_name,
                        business_type=business_type,
                        currency_code="INR",
                        timezone="Asia/Kolkata",
                    )
                )

        for category_id, key, name, order in CATEGORIES:
            category = session.scalar(
                select(ExpenseCategory).where(ExpenseCategory.category_key == key)
            )
            if category is None:
                session.add(
                    ExpenseCategory(
                        id=category_id,
                        category_key=key,
                        category_name=name,
                        is_active=True,
                        display_order=order,
                    )
                )

        for row in DEMO_TRANSACTIONS:
            transaction_id, merchant_id, occurred_at, amount, status, transaction_type, method, parent_id = row
            transaction_uuid = UUID(transaction_id)
            if session.get(Transaction, transaction_uuid) is None:
                session.add(
                    Transaction(
                        id=transaction_uuid,
                        merchant_id=UUID(merchant_id),
                        source_transaction_id=f"demo_2026_{transaction_id[-4:]}",
                        occurred_at=_demo_datetime(occurred_at),
                        amount=Decimal(amount),
                        currency_code="INR",
                        status=status,
                        transaction_type=transaction_type,
                        payment_method=method,
                        source_type="synthetic_fixture",
                        source_record_reference=f"demo_fixture_v1:transactions:{transaction_id[-4:]}",
                        original_transaction_id=UUID(parent_id) if parent_id else None,
                    )
                )

        session.flush()
        for row in DEMO_EXPENSES:
            expense_id, merchant_id, category_id, expense_date, amount, description = row
            expense_uuid = UUID(expense_id)
            if session.get(Expense, expense_uuid) is None:
                session.add(
                    Expense(
                        id=expense_uuid,
                        merchant_id=UUID(merchant_id),
                        category_id=UUID(category_id),
                        amount=Decimal(amount),
                        currency_code="INR",
                        expense_date=date.fromisoformat(expense_date),
                        description=description,
                        source_type="synthetic_fixture",
                        idempotency_key=f"demo-seed-{expense_id[-4:]}",
                    )
                )


if __name__ == "__main__":
    seed()

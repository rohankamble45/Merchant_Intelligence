import os
from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Expense, ExpenseCategory, Merchant, Transaction


@pytest.fixture(scope="session")
def database_engine():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.fail("TEST_DATABASE_URL must point to a dedicated empty PostgreSQL test database.")
    url = make_url(database_url)
    if url.get_backend_name() != "postgresql":
        pytest.fail("Database integration tests require PostgreSQL.")
    if not url.database or "test" not in url.database.lower():
        pytest.fail("Refusing to run database tests unless the database name contains 'test'.")
    if url.host not in {"localhost", "127.0.0.1", "::1"}:
        pytest.fail("Database tests only accept a local PostgreSQL host.")
    engine = create_engine(database_url, pool_pre_ping=True)
    yield engine
    engine.dispose()


@pytest.fixture()
def db_session(database_engine):
    connection = database_engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, expire_on_commit=False)
    try:
        yield session
    finally:
        session.close()
        if transaction.is_active:
            transaction.rollback()
        connection.close()


def test_migration_created_expected_tables(database_engine):
    inspector = inspect(database_engine)
    table_names = set(inspector.get_table_names())

    assert {
        "alembic_version",
        "merchants",
        "expense_categories",
        "transactions",
        "expenses",
    } <= table_names
    with database_engine.connect() as connection:
        revision = connection.scalar(text("SELECT version_num FROM alembic_version"))
    assert revision == "20261219_0001"


def test_foreign_keys_and_merchant_separation(db_session):
    merchant_a = Merchant(display_name="Synthetic A", business_type="retail")
    merchant_b = Merchant(display_name="Synthetic B", business_type="retail")
    category = ExpenseCategory(category_key="TEST-CAT", category_name="Test")
    db_session.add_all([merchant_a, merchant_b, category])
    db_session.flush()

    row_a = Expense(
        merchant_id=merchant_a.id,
        category_id=category.id,
        amount=Decimal("12.30"),
        currency_code="INR",
        expense_date=date(2026, 1, 1),
        source_type="merchant_entered",
    )
    row_b = Expense(
        merchant_id=merchant_b.id,
        category_id=category.id,
        amount=Decimal("12.30"),
        currency_code="INR",
        expense_date=date(2026, 1, 1),
        source_type="merchant_entered",
    )
    db_session.add_all([row_a, row_b])
    db_session.flush()

    scoped_rows = db_session.scalars(
        select(Expense).where(Expense.merchant_id == merchant_a.id)
    ).all()
    assert [row.id for row in scoped_rows] == [row_a.id]
    assert db_session.get(ExpenseCategory, category.id) is not None


def test_database_rejects_invalid_amounts_and_orphan_foreign_keys(db_session):
    merchant = Merchant(display_name="Synthetic", business_type="retail")
    category = ExpenseCategory(category_key="TEST-NEG", category_name="Test")
    db_session.add_all([merchant, category])
    db_session.flush()

    invalid_expense = Expense(
        merchant_id=merchant.id,
        category_id=category.id,
        amount=Decimal("0.00"),
        currency_code="INR",
        expense_date="2026-01-01",
        source_type="merchant_entered",
    )
    db_session.add(invalid_expense)
    with pytest.raises(IntegrityError):
        db_session.flush()
    db_session.rollback()


def test_database_rejects_orphan_merchant_foreign_key(db_session):
    category = ExpenseCategory(category_key="TEST-FK", category_name="Test")
    db_session.add(category)
    db_session.flush()
    row = Expense(
        merchant_id=uuid4(),
        category_id=category.id,
        amount=Decimal("3.00"),
        currency_code="INR",
        expense_date=date(2026, 1, 1),
        source_type="merchant_entered",
    )
    db_session.add(row)

    with pytest.raises(IntegrityError):
        db_session.flush()
    db_session.rollback()


def test_idempotency_key_is_merchant_scoped(db_session):
    merchants = [
        Merchant(display_name=f"Synthetic {index}", business_type="retail") for index in range(2)
    ]
    category = ExpenseCategory(category_key="TEST-IDEMP", category_name="Test")
    db_session.add_all([*merchants, category])
    db_session.flush()

    def make_expense(merchant_id):
        return Expense(
            merchant_id=merchant_id,
            category_id=category.id,
            amount=Decimal("1.23"),
            currency_code="INR",
            expense_date=date(2026, 1, 1),
            source_type="merchant_entered",
            idempotency_key="same-request",
        )

    db_session.add_all([make_expense(merchants[0].id), make_expense(merchants[1].id)])
    db_session.flush()
    db_session.add(make_expense(merchants[0].id))
    with pytest.raises(IntegrityError):
        db_session.flush()
    db_session.rollback()


def test_adjustment_link_cannot_cross_merchants(db_session):
    merchants = [
        Merchant(display_name=f"Synthetic {index}", business_type="retail") for index in range(2)
    ]
    db_session.add_all(merchants)
    db_session.flush()

    original = Transaction(
        merchant_id=merchants[1].id,
        occurred_at=datetime(2026, 1, 1, tzinfo=UTC),
        amount=Decimal("10.00"),
        currency_code="INR",
        status="SUCCESS",
        source_type="synthetic_fixture",
    )
    db_session.add(original)
    db_session.flush()
    adjustment = Transaction(
        merchant_id=merchants[0].id,
        occurred_at=datetime(2026, 1, 2, tzinfo=UTC),
        amount=Decimal("2.00"),
        currency_code="INR",
        status="SUCCESS",
        transaction_type="REFUND",
        source_type="synthetic_fixture",
        original_transaction_id=original.id,
    )
    db_session.add(adjustment)

    with pytest.raises(IntegrityError):
        db_session.flush()
    db_session.rollback()


def test_amount_is_stored_as_exact_decimal(db_session):
    merchant = Merchant(display_name="Synthetic", business_type="retail")
    db_session.add(merchant)
    db_session.flush()
    row = Transaction(
        merchant_id=merchant.id,
        occurred_at=datetime(2026, 1, 1, tzinfo=UTC),
        amount=Decimal("123456789012.34"),
        currency_code="INR",
        status="SUCCESS",
        transaction_type="INCOMING",
        source_type="synthetic_fixture",
    )
    db_session.add(row)
    db_session.flush()

    persisted_amount = db_session.scalar(select(Transaction.amount).where(Transaction.id == row.id))
    assert persisted_amount == Decimal("123456789012.34")
    assert isinstance(persisted_amount, Decimal)

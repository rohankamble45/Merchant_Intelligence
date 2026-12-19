import os
from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import UUID

import pytest
from analytics_golden import EXPECTED, MA, MB, RENT, records
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.analytics.periods import previous_equal_elapsed_period, resolve_period
from app.analytics.services import (
    compare_periods,
    get_expense_breakdown,
    get_expense_summary,
    get_period_summary,
)
from app.models import Expense, Transaction
from app.schemas.analytics import (
    Availability,
    ComparePeriodsInput,
    ComparisonMetric,
    ExpenseBreakdownInput,
    ExpenseSummaryInput,
    PeriodInput,
    PeriodSummaryInput,
)


@pytest.fixture()
def db_session():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.fail("TEST_DATABASE_URL must point to the dedicated local PostgreSQL test database.")
    url = make_url(database_url)
    if (
        url.get_backend_name() != "postgresql"
        or url.host not in {"localhost", "127.0.0.1", "::1"}
        or not url.database
        or "test" not in url.database.lower()
    ):
        pytest.fail(
            "Refusing analytics tests outside a local PostgreSQL database named as a test DB."
        )
    engine = create_engine(database_url, pool_pre_ping=True)
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, expire_on_commit=False)
    try:
        session.add_all(records())
        session.flush()
        yield session
    finally:
        session.close()
        if transaction.is_active:
            transaction.rollback()
        connection.close()
        engine.dispose()


def period(start: date, end: date) -> PeriodInput:
    return PeriodInput(period_start=start, period_end=end)


def test_independent_synthetic_golden_summary_by_period(db_session):
    january = get_period_summary(
        db_session,
        MA,
        PeriodSummaryInput(period=period(date(2026, 1, 1), date(2026, 1, 31))),
    )
    february = get_period_summary(
        db_session,
        MA,
        PeriodSummaryInput(period=period(date(2026, 2, 1), date(2026, 2, 28))),
    )

    assert (
        january.gross_collections,
        january.refund_total,
        january.reversal_total,
        january.net_collections,
        january.successful_transaction_count,
    ) == EXPECTED["a_january"]
    assert (
        february.gross_collections,
        february.refund_total,
        february.reversal_total,
        february.net_collections,
        february.successful_transaction_count,
    ) == EXPECTED["a_february"]
    assert january.failed_transaction_count == 1
    assert january.pending_transaction_count == 1
    assert january.availability == Availability.AVAILABLE
    assert "synthetic_fixture" in january.provenance


def test_expense_summary_and_breakdown_reconcile_to_golden_values(db_session):
    request = ExpenseBreakdownInput(period=period(date(2026, 1, 1), date(2026, 1, 31)))
    summary = get_expense_summary(
        db_session,
        MA,
        ExpenseSummaryInput(period=request.period),
    )
    breakdown = get_expense_breakdown(db_session, MA, request)

    assert summary.recorded_expense_total == EXPECTED["a_january_expenses"]
    assert summary.expense_count == 2
    assert (
        sum((row.amount for row in breakdown.categories), Decimal("0.00"))
        == summary.recorded_expense_total
    )
    assert [(row.category_name, row.amount) for row in breakdown.categories] == [
        ("Rent", Decimal("500.00")),
        ("Supplies", Decimal("200.00")),
    ]


def test_empty_period_is_zero_and_explicitly_no_records(db_session):
    result = get_period_summary(
        db_session,
        MA,
        PeriodSummaryInput(period=period(date(2026, 4, 1), date(2026, 4, 2))),
    )
    assert result.gross_collections == Decimal("0.00")
    assert result.net_collections == Decimal("0.00")
    assert result.transaction_record_count == 0
    assert result.availability == Availability.NO_RECORDS
    assert result.provenance == []
    expenses = get_expense_summary(
        db_session,
        MA,
        ExpenseSummaryInput(period=period(date(2026, 4, 1), date(2026, 4, 2))),
    )
    assert expenses.recorded_expense_total == Decimal("0.00")
    assert expenses.availability == Availability.NO_RECORDS


def test_one_transaction_has_exact_decimal_value(db_session):
    result = get_period_summary(
        db_session,
        MA,
        PeriodSummaryInput(period=period(date(2026, 1, 5), date(2026, 1, 5))),
    )
    assert result.gross_collections == Decimal("1000.00")
    assert result.net_collections == Decimal("1000.00")
    assert result.successful_transaction_count == 1


def test_period_boundaries_are_local_dates_with_half_open_instants(db_session):
    # 2026-02-01 00:00 Asia/Kolkata is 2026-01-31 18:30 UTC.
    row = Transaction(
        id=UUID("10000000-0000-4000-8000-000000000099"),
        merchant_id=MA,
        occurred_at=datetime(2026, 1, 31, 18, 30, tzinfo=UTC),
        amount=Decimal("0.01"),
        currency_code="INR",
        status="SUCCESS",
        transaction_type="INCOMING",
        source_type="synthetic_fixture",
    )
    db_session.add(row)
    db_session.flush()
    january = get_period_summary(
        db_session,
        MA,
        PeriodSummaryInput(period=period(date(2026, 1, 1), date(2026, 1, 31))),
    )
    february = get_period_summary(
        db_session,
        MA,
        PeriodSummaryInput(period=period(date(2026, 2, 1), date(2026, 2, 1))),
    )
    assert january.gross_collections == Decimal("3500.00")
    assert february.gross_collections == Decimal("0.01")


def test_merchant_scope_and_second_merchant_expected_values(db_session):
    result = get_period_summary(
        db_session,
        MB,
        PeriodSummaryInput(period=period(date(2026, 1, 1), date(2026, 1, 31))),
    )
    assert (
        result.gross_collections,
        result.refund_total,
        result.reversal_total,
        result.net_collections,
        result.successful_transaction_count,
    ) == EXPECTED["b_january"]
    expense = get_expense_summary(
        db_session,
        MB,
        ExpenseSummaryInput(period=period(date(2026, 1, 1), date(2026, 1, 31))),
    )
    assert expense.recorded_expense_total == EXPECTED["b_january_expenses"]


def test_adjustments_must_be_linked_and_cannot_exceed_original(db_session):
    db_session.add(
        Transaction(
            id=UUID("10000000-0000-4000-8000-000000000090"),
            merchant_id=MA,
            occurred_at=datetime(2026, 3, 2, tzinfo=UTC),
            amount=Decimal("700.00"),
            currency_code="INR",
            status="SUCCESS",
            transaction_type="REFUND",
            original_transaction_id=UUID("10000000-0000-4000-8000-000000000001"),
            source_type="synthetic_fixture",
        )
    )
    db_session.flush()
    result = get_period_summary(
        db_session,
        MA,
        PeriodSummaryInput(period=period(date(2026, 3, 1), date(2026, 3, 3))),
    )
    assert result.refund_total == Decimal("0.00")
    assert result.net_collections == Decimal("50.00")
    assert result.availability == Availability.PARTIAL
    assert result.excluded_record_count == 1


def test_unknown_status_or_transaction_type_makes_result_partial(db_session):
    db_session.add(
        Transaction(
            id=UUID("10000000-0000-4000-8000-000000000091"),
            merchant_id=MA,
            occurred_at=datetime(2026, 3, 2, tzinfo=UTC),
            amount=Decimal("10.00"),
            currency_code="INR",
            status="UNKNOWN",
            transaction_type="INCOMING",
            source_type="authorised_import",
        )
    )
    db_session.add(
        Transaction(
            id=UUID("10000000-0000-4000-8000-000000000092"),
            merchant_id=MA,
            occurred_at=datetime(2026, 3, 2, 1, tzinfo=UTC),
            amount=Decimal("20.00"),
            currency_code="INR",
            status="SUCCESS",
            transaction_type="PAYMENT",
            source_type="authorised_import",
        )
    )
    db_session.flush()
    result = get_period_summary(
        db_session,
        MA,
        PeriodSummaryInput(period=period(date(2026, 3, 1), date(2026, 3, 3))),
    )
    assert result.availability == Availability.PARTIAL
    assert result.excluded_record_count == 2
    assert "payment_transaction" in result.provenance


def test_duplicate_source_transaction_is_counted_once_and_marked_partial(db_session):
    occurred = datetime(2026, 4, 2, 12, tzinfo=UTC)
    rows = [
        Transaction(
            id=UUID(f"10000000-0000-4000-8000-00000000009{index}"),
            merchant_id=MA,
            source_transaction_id="source-replay-1",
            occurred_at=occurred,
            amount=Decimal("25.00"),
            currency_code="INR",
            status="SUCCESS",
            transaction_type="INCOMING",
            source_type="authorised_import",
        )
        for index in (3, 4)
    ]
    db_session.add_all(rows)
    db_session.flush()
    result = get_period_summary(
        db_session,
        MA,
        PeriodSummaryInput(period=period(date(2026, 4, 1), date(2026, 4, 3))),
    )
    assert result.gross_collections == Decimal("25.00")
    assert result.successful_transaction_count == 1
    assert result.availability == Availability.PARTIAL
    assert result.excluded_record_count == 1


def test_percentage_uses_decimal_half_up_rounding_without_money_float(db_session):
    db_session.add_all(
        [
            # January golden expenses total INR 700.00; this makes the baseline 2,000.00.
            Expense(
                merchant_id=MA,
                category_id=RENT,
                amount=Decimal("1300.00"),
                currency_code="INR",
                expense_date=date(2026, 1, 30),
                source_type="merchant_entered",
            ),
            Expense(
                merchant_id=MA,
                category_id=RENT,
                amount=Decimal("20.10"),
                currency_code="INR",
                expense_date=date(2026, 3, 2),
                source_type="merchant_entered",
            ),
        ]
    )
    db_session.flush()
    comparison = compare_periods(
        db_session,
        MA,
        ComparePeriodsInput(
            metric=ComparisonMetric.RECORDED_EXPENSES,
            current_period=period(date(2026, 3, 1), date(2026, 3, 3)),
            comparison_period=period(date(2026, 1, 1), date(2026, 1, 31)),
        ),
    )
    assert comparison.absolute_change == Decimal("-1979.90")
    # A negative 98.995% change rounds away from zero to -99.00% by HALF_UP.
    assert comparison.percentage_change == Decimal("-99.00")
    assert "merchant_entered" in comparison.current.provenance


def test_compare_periods_uses_decimal_rounding_and_zero_baseline_reason(db_session):
    comparison = compare_periods(
        db_session,
        MA,
        ComparePeriodsInput(
            metric=ComparisonMetric.COLLECTIONS,
            current_period=period(date(2026, 2, 1), date(2026, 2, 28)),
            comparison_period=period(date(2026, 1, 1), date(2026, 1, 31)),
        ),
    )
    assert comparison.current.value == Decimal("1300.00")
    assert comparison.comparison.value == Decimal("3500.00")
    assert comparison.absolute_change == Decimal("-2200.00")
    assert comparison.percentage_change == Decimal("-62.86")

    zero_baseline = compare_periods(
        db_session,
        MA,
        ComparePeriodsInput(
            metric=ComparisonMetric.RECORDED_EXPENSES,
            current_period=period(date(2026, 1, 1), date(2026, 1, 31)),
            comparison_period=period(date(2026, 4, 1), date(2026, 4, 30)),
        ),
    )
    assert zero_baseline.percentage_change is None
    assert zero_baseline.percentage_change_reason == "zero_comparison_baseline"


def test_period_resolver_rejects_future_long_and_naive_ranges():
    aware_now = datetime(2026, 3, 15, 12, 0, tzinfo=UTC)
    assert resolve_period(PeriodInput(), now=aware_now).start_date == date(2026, 3, 1)
    at_month_start = resolve_period(PeriodInput(), now=datetime(2026, 2, 28, 18, 30, tzinfo=UTC))
    assert at_month_start.start_at == at_month_start.end_at
    with pytest.raises(ValueError, match="future"):
        resolve_period(period(date(2026, 3, 1), date(2026, 3, 16)), now=aware_now)
    with pytest.raises(ValueError, match="366"):
        resolve_period(period(date(2025, 1, 1), date(2026, 1, 2)), now=aware_now)
    with pytest.raises(ValueError, match="timezone-aware"):
        resolve_period(PeriodInput(), now=datetime(2026, 3, 15))


def test_previous_month_comparison_caps_to_previous_month_length():
    current = resolve_period(
        period(date(2026, 3, 1), date(2026, 3, 31)),
        now=datetime(2026, 4, 1, tzinfo=UTC),
    )
    previous = previous_equal_elapsed_period(current)
    assert previous.period_start == date(2026, 2, 1)
    assert previous.period_end == date(2026, 2, 28)


def test_missing_merchant_context_does_not_return_zero_summary(db_session):
    unknown = UUID("00000000-0000-4000-8000-000000000099")
    with pytest.raises(LookupError, match="known merchant"):
        get_period_summary(
            db_session,
            unknown,
            PeriodSummaryInput(period=period(date(2026, 1, 1), date(2026, 1, 31))),
        )


def test_client_analytics_input_cannot_supply_merchant_identity():
    with pytest.raises(ValidationError, match="merchant_id"):
        PeriodSummaryInput(
            merchant_id=MA,
            period=period(date(2026, 1, 1), date(2026, 1, 31)),
        )

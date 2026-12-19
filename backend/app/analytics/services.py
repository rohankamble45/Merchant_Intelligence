from collections import defaultdict
from collections.abc import Sequence
from datetime import UTC, datetime
from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID

from sqlalchemy.orm import Session

from app.analytics.periods import resolve_period
from app.models import Expense, ExpenseCategory, Transaction
from app.repositories.analytics import AnalyticsRepository
from app.schemas.analytics import (
    Availability,
    ComparePeriodsInput,
    ComparePeriodsOutput,
    ComparisonMetric,
    ComparisonPeriodPair,
    ComparisonValue,
    ExpenseBreakdownInput,
    ExpenseBreakdownOutput,
    ExpenseCategoryTotal,
    ExpenseSummaryInput,
    ExpenseSummaryOutput,
    PeriodSummaryInput,
    PeriodSummaryOutput,
    ResolvedPeriod,
)

ZERO = Decimal("0.00")
CENT = Decimal("0.01")
SUPPORTED_TRANSACTION_TYPES = {"INCOMING", "REFUND", "REVERSAL"}
KNOWN_STATUSES = {
    "SUCCESS",
    "FAILED",
    "PENDING",
    "REFUNDED",
    "PARTIALLY_REFUNDED",
    "REVERSED",
    "UNKNOWN",
}
ADJUSTMENT_LIFECYCLE_STATUSES = {"REFUNDED", "PARTIALLY_REFUNDED", "REVERSED"}


class AnalyticsDataIntegrityError(ValueError):
    """Raised when stored amounts violate the approved canonical money rules."""


def _check_money(amount: Decimal) -> None:
    if not isinstance(amount, Decimal):
        raise AnalyticsDataIntegrityError("Stored monetary values must be Decimal")
    if not amount.is_finite() or amount < ZERO:
        raise AnalyticsDataIntegrityError("Stored monetary values must be finite and nonnegative")
    if amount.as_tuple().exponent < -2:
        raise AnalyticsDataIntegrityError("Stored monetary values cannot exceed two decimal places")


def _provenance(source_types: set[str], *, derived: bool = True) -> list[str]:
    values: set[str] = set()
    if "merchant_entered" in source_types:
        values.add("merchant_entered")
    if "synthetic_fixture" in source_types:
        values.add("synthetic_fixture")
    if "authorised_import" in source_types:
        values.add("payment_transaction")
    if derived and source_types:
        values.add("backend_derived")
    return sorted(values)


def _duplicate_transaction_ids(rows: Sequence[Transaction]) -> set[UUID]:
    by_source_id: dict[str, list[Transaction]] = defaultdict(list)
    for row in rows:
        if row.source_transaction_id:
            by_source_id[row.source_transaction_id].append(row)
    duplicates: set[UUID] = set()
    for source_rows in by_source_id.values():
        if len(source_rows) < 2:
            continue
        canonical = source_rows[0]
        identical = all(
            (
                row.transaction_type,
                row.status,
                row.occurred_at,
                row.amount,
                row.currency_code,
                row.original_transaction_id,
                row.source_type,
            )
            == (
                canonical.transaction_type,
                canonical.status,
                canonical.occurred_at,
                canonical.amount,
                canonical.currency_code,
                canonical.original_transaction_id,
                canonical.source_type,
            )
            for row in source_rows[1:]
        )
        # Exact replay duplicates can be safely counted once. Conflicting rows
        # sharing a source key are all excluded because neither is authoritative.
        duplicates.update(row.id for row in (source_rows[1:] if identical else source_rows))
    return duplicates


def get_period_summary(
    session: Session,
    merchant_id: UUID,
    request: PeriodSummaryInput,
    *,
    now: datetime | None = None,
) -> PeriodSummaryOutput:
    """Return tenant-scoped recorded incoming collections and linked adjustments."""
    period = resolve_period(request.period, now=now)
    repository = AnalyticsRepository(session)
    currency = repository.merchant_currency(merchant_id)
    rows = repository.transactions(merchant_id, period)
    duplicate_ids = _duplicate_transaction_ids(rows)
    parents = repository.transaction_parents(merchant_id, rows)

    target_parent_ids = {
        row.original_transaction_id for row in rows if row.original_transaction_id is not None
    }
    all_adjustments = repository.adjustments_for_parents(merchant_id, target_parent_ids)
    adjustment_totals: dict[UUID, Decimal] = defaultdict(lambda: ZERO)
    adjustment_source_ids: dict[UUID, list[str]] = defaultdict(list)
    invalid_parent_ids: set[UUID] = set()
    for adjustment in all_adjustments:
        _check_money(adjustment.amount)
        parent_id = adjustment.original_transaction_id
        if parent_id is not None:
            adjustment_totals[parent_id] += adjustment.amount
            if adjustment.source_transaction_id:
                adjustment_source_ids[parent_id].append(adjustment.source_transaction_id)
    for parent_id, total in adjustment_totals.items():
        parent = parents.get(parent_id)
        if parent is None or parent.transaction_type != "INCOMING" or parent.status != "SUCCESS":
            invalid_parent_ids.add(parent_id)
        else:
            _check_money(parent.amount)
            if total > parent.amount:
                invalid_parent_ids.add(parent_id)
        source_ids = adjustment_source_ids[parent_id]
        if len(source_ids) != len(set(source_ids)):
            invalid_parent_ids.add(parent_id)

    gross = ZERO
    refunds = ZERO
    reversals = ZERO
    successful_count = failed_count = pending_count = 0
    excluded_count = len(duplicate_ids)
    partial = bool(duplicate_ids)
    source_types: set[str] = set()

    for row in rows:
        source_types.add(row.source_type)
        if row.id in duplicate_ids:
            continue
        _check_money(row.amount)
        if row.currency_code.strip() != currency:
            partial = True
            excluded_count += 1
            continue
        kind = row.transaction_type
        status = row.status
        if kind not in SUPPORTED_TRANSACTION_TYPES or status not in KNOWN_STATUSES:
            partial = True
            excluded_count += 1
            continue
        if status == "UNKNOWN" or status in ADJUSTMENT_LIFECYCLE_STATUSES:
            partial = True
            excluded_count += 1
            continue
        if status in {"FAILED", "PENDING"}:
            excluded_count += 1
            if kind == "INCOMING":
                if status == "FAILED":
                    failed_count += 1
                else:
                    pending_count += 1
            continue
        if status != "SUCCESS":
            partial = True
            excluded_count += 1
            continue

        if kind == "INCOMING":
            if row.original_transaction_id is not None:
                partial = True
                excluded_count += 1
                continue
            gross += row.amount
            successful_count += 1
            continue

        parent_id = row.original_transaction_id
        parent = parents.get(parent_id) if parent_id is not None else None
        if (
            parent_id is None
            or parent is None
            or parent.transaction_type != "INCOMING"
            or parent.status != "SUCCESS"
            or parent.currency_code.strip() != currency
            or parent_id in invalid_parent_ids
        ):
            partial = True
            excluded_count += 1
            continue
        if kind == "REFUND":
            refunds += row.amount
        else:
            reversals += row.amount

    availability = (
        Availability.NO_RECORDS
        if not rows
        else Availability.PARTIAL
        if partial
        else Availability.AVAILABLE
    )
    return PeriodSummaryOutput(
        period=period,
        currency=currency,
        availability=availability,
        provenance=_provenance(source_types),
        excluded_record_count=excluded_count,
        gross_collections=gross,
        refund_total=refunds,
        reversal_total=reversals,
        net_collections=gross - refunds - reversals,
        successful_transaction_count=successful_count,
        failed_transaction_count=failed_count,
        pending_transaction_count=pending_count,
        transaction_record_count=len(rows),
    )


def _expense_records(
    session: Session,
    merchant_id: UUID,
    period: ResolvedPeriod,
) -> tuple[str, list[tuple[Expense, ExpenseCategory]], int, set[str]]:
    repository = AnalyticsRepository(session)
    currency = repository.merchant_currency(merchant_id)
    records = repository.expenses(merchant_id, period)
    source_types: set[str] = set()
    excluded_count = 0
    valid_records: list[tuple[Expense, ExpenseCategory]] = []
    for expense, category in records:
        source_types.add(expense.source_type)
        _check_money(expense.amount)
        if expense.currency_code.strip() != currency:
            excluded_count += 1
            continue
        if expense.source_type not in {"merchant_entered", "synthetic_fixture"}:
            excluded_count += 1
            continue
        valid_records.append((expense, category))
    return currency, valid_records, excluded_count, source_types


def get_expense_summary(
    session: Session,
    merchant_id: UUID,
    request: ExpenseSummaryInput,
    *,
    now: datetime | None = None,
) -> ExpenseSummaryOutput:
    """Sum recorded merchant-entered expenses by their local expense date."""
    period = resolve_period(request.period, now=now)
    currency, records, excluded, sources = _expense_records(session, merchant_id, period)
    return ExpenseSummaryOutput(
        period=period,
        currency=currency,
        availability=(
            Availability.NO_RECORDS
            if not records and not excluded
            else Availability.PARTIAL
            if excluded
            else Availability.AVAILABLE
        ),
        provenance=_provenance(sources),
        excluded_record_count=excluded,
        recorded_expense_total=sum((row.amount for row, _ in records), ZERO),
        expense_count=len(records),
    )


def get_expense_breakdown(
    session: Session,
    merchant_id: UUID,
    request: ExpenseBreakdownInput,
    *,
    now: datetime | None = None,
) -> ExpenseBreakdownOutput:
    """Return exact recorded-expense totals grouped by configured category."""
    period = resolve_period(request.period, now=now)
    currency, records, excluded, sources = _expense_records(session, merchant_id, period)
    grouped: dict[UUID, tuple[ExpenseCategory, Decimal, int]] = {}
    for expense, category in records:
        category_id = category.id
        previous = grouped.get(category_id)
        if previous is None:
            grouped[category_id] = (category, expense.amount, 1)
        else:
            grouped[category_id] = (category, previous[1] + expense.amount, previous[2] + 1)
    categories = [
        ExpenseCategoryTotal(
            category_id=category.id,
            category_key=category.category_key,
            category_name=category.category_name,
            display_order=category.display_order,
            amount=amount,
            expense_count=count,
        )
        for category, amount, count in grouped.values()
    ]
    categories.sort(
        key=lambda value: (
            value.display_order,
            value.category_name.casefold(),
            str(value.category_id),
        )
    )
    total = sum((row.amount for row, _ in records), ZERO)
    return ExpenseBreakdownOutput(
        period=period,
        currency=currency,
        availability=(
            Availability.NO_RECORDS
            if not records and not excluded
            else Availability.PARTIAL
            if excluded
            else Availability.AVAILABLE
        ),
        provenance=_provenance(sources),
        excluded_record_count=excluded,
        recorded_expense_total=total,
        expense_count=len(records),
        categories=categories,
    )


def compare_periods(
    session: Session,
    merchant_id: UUID,
    request: ComparePeriodsInput,
    *,
    now: datetime | None = None,
) -> ComparePeriodsOutput:
    """Compare one approved P0 metric across two explicitly resolved periods."""
    reference_now = now or datetime.now(UTC)
    current_period = resolve_period(request.current_period, now=reference_now)
    comparison_period = resolve_period(request.comparison_period, now=reference_now)
    repository = AnalyticsRepository(session)
    currency = repository.merchant_currency(merchant_id)

    if request.metric == ComparisonMetric.COLLECTIONS:
        current = get_period_summary(
            session,
            merchant_id,
            PeriodSummaryInput(period=request.current_period),
            now=reference_now,
        )
        previous = get_period_summary(
            session,
            merchant_id,
            PeriodSummaryInput(period=request.comparison_period),
            now=reference_now,
        )
        current_value: Decimal | int = current.net_collections
        previous_value: Decimal | int = previous.net_collections
    elif request.metric == ComparisonMetric.RECORDED_EXPENSES:
        current = get_expense_summary(
            session,
            merchant_id,
            ExpenseSummaryInput(period=request.current_period),
            now=reference_now,
        )
        previous = get_expense_summary(
            session,
            merchant_id,
            ExpenseSummaryInput(period=request.comparison_period),
            now=reference_now,
        )
        current_value = current.recorded_expense_total
        previous_value = previous.recorded_expense_total
    else:
        current = get_period_summary(
            session,
            merchant_id,
            PeriodSummaryInput(period=request.current_period),
            now=reference_now,
        )
        previous = get_period_summary(
            session,
            merchant_id,
            PeriodSummaryInput(period=request.comparison_period),
            now=reference_now,
        )
        current_value = current.successful_transaction_count
        previous_value = previous.successful_transaction_count

    unavailable = {Availability.UNAVAILABLE}
    if current.availability in unavailable or previous.availability in unavailable:
        absolute_change = None
        percentage = None
        reason = "data_unavailable"
    else:
        absolute_change = current_value - previous_value
        if previous_value == 0:
            percentage = None
            reason = "zero_comparison_baseline"
        else:
            percentage = (
                (Decimal(current_value) - Decimal(previous_value))
                * Decimal("100")
                / Decimal(previous_value)
            ).quantize(CENT, rounding=ROUND_HALF_UP)
            reason = None

    return ComparePeriodsOutput(
        metric=request.metric,
        currency=(
            currency if request.metric != ComparisonMetric.SUCCESSFUL_TRANSACTION_COUNT else None
        ),
        periods=ComparisonPeriodPair(current=current_period, comparison=comparison_period),
        current=ComparisonValue(
            value=current_value,
            availability=current.availability,
            provenance=current.provenance,
        ),
        comparison=ComparisonValue(
            value=previous_value,
            availability=previous.availability,
            provenance=previous.provenance,
        ),
        absolute_change=absolute_change,
        percentage_change=percentage,
        percentage_change_reason=reason,
    )

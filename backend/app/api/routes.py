# ruff: noqa: B008

import zipfile
from datetime import UTC, date, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Request, Response, UploadFile
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.ai.evaluation import classify_question
from app.ai.ollama_adapter import OllamaAdapter, OllamaError
from app.analytics.periods import previous_equal_elapsed_period, resolve_period
from app.analytics.services import (
    compare_periods,
    get_expense_breakdown,
    get_expense_summary,
    get_period_summary,
)
from app.core.auth import (
    SESSION_COOKIE_NAME,
    SESSION_TTL_SECONDS,
    MerchantSession,
    cookie_secure,
    create_session_token,
    get_current_merchant,
    get_merchant_session,
    require_csrf,
    validate_browser_origin,
)
from app.core.errors import ApiProblem
from app.db.session import get_session
from app.models import Expense, ExpenseCategory, Merchant, Transaction
from app.repositories.api import (
    get_expense_by_idempotency_key,
    get_expense_category,
    get_transaction,
    list_expense_categories,
    list_expenses,
    list_transactions,
)
from app.schemas.analytics import (
    Availability,
    ComparePeriodsInput,
    ExpenseBreakdownInput,
    ExpenseSummaryInput,
    PeriodInput,
    PeriodSummaryInput,
)
from app.schemas.api import ApiEnvelope, success_envelope
from app.schemas.routes import (
    ApiPagination,
    CollectionSummaryData,
    CompareData,
    CompareQuery,
    CreateDemoSessionRequest,
    CreateExpenseRequest,
    DashboardSummaryData,
    DemoSessionData,
    ExpenseBreakdownData,
    ExpenseCategoriesData,
    ExpenseCategoryData,
    ExpenseData,
    ExpenseListData,
    ExpenseListQuery,
    MeData,
    MerchantData,
    PeriodQuery,
    RecordedExpenseSummaryData,
    TransactionData,
    TransactionListData,
    TransactionListQuery,
)
from app.services.statement_import import MAX_BYTES, parse_statement

router = APIRouter(prefix="/api/v1")


@router.post("/assistant/ask", tags=["assistant"])
async def ask_assistant(
    body: dict[str, str],
    request: Request,
    session: Session = Depends(get_session),
    merchant: Merchant = Depends(get_current_merchant),
) -> ApiEnvelope[dict[str, object]]:
    question = body.get("question", "").strip()
    if not question or len(question) > 2000 or set(body) != {"question"}:
        raise ApiProblem(422, "VALIDATION_ERROR", "Enter a question up to 2,000 characters.")
    intent = classify_question(question)
    if intent == "unsupported":
        return success_envelope(
            {
                "status": "unsupported",
                "answer": (
                    "This demo assistant can use recorded collections and expenses for the "
                    "currently selected synthetic demo merchant. It can summarize collections, "
                    "summarize expenses, show expense categories, and compare reporting periods."
                ),
                "limitations": [
                    "It only uses this demo merchant's recorded data. It cannot access other "
                    "merchants, bank accounts, or cash records."
                ],
            },
            request.state.request_id,
        )
    elif intent == "expenses":
        result = get_expense_summary(session, merchant.id, ExpenseSummaryInput())
        context = (
            f"intent=expenses; recorded_expense_total={result.recorded_expense_total}; "
            f"currency={result.currency}; count={result.expense_count}; "
            f"availability={result.availability}; period={result.period.start_date}..{result.period.end_date}."
        )
    elif intent == "expense_breakdown":
        result = get_expense_breakdown(session, merchant.id, ExpenseBreakdownInput())
        categories = "; ".join(f"{item.category_name}={item.amount}" for item in result.categories)
        context = (
            f"intent=expense_breakdown; recorded_expense_total={result.recorded_expense_total}; "
            f"currency={result.currency}; availability={result.availability}; "
            f"period={result.period.start_date}..{result.period.end_date}; categories={categories or 'none'}."
        )
    elif intent == "compare":
        metric = (
            "recorded_expenses"
            if any(w in question.casefold() for w in ("expense", "spend", "cost"))
            else "collections"
        )
        result = compare_periods(
            session,
            merchant.id,
            ComparePeriodsInput(
                metric=metric, current_period=PeriodInput(), comparison_period=PeriodInput()
            ),
        )
        context = f"intent=compare; metric={result.metric}; result={result.model_dump_json()}"
    elif intent == "collections":
        result = get_period_summary(session, merchant.id, PeriodSummaryInput())
        context = (
            f"intent=collections; recorded_net_collections={result.net_collections}; "
            f"currency={result.currency}; successful_transactions={result.successful_transaction_count}; "
            f"availability={result.availability}; period={result.period.start_date}..{result.period.end_date}."
        )
    else:
        context = ""
    try:
        answer = await OllamaAdapter().generate(question, context)
    except OllamaError as exc:
        raise ApiProblem(
            503,
            "DEPENDENCY_UNAVAILABLE",
            "The local assistant is unavailable right now. Please try again.",
            retryable=exc.code in {"timeout", "unavailable"},
        ) from exc
    return success_envelope(answer.model_dump(), request.state.request_id)


def _merchant_data(merchant: Merchant) -> MerchantData:
    return MerchantData(
        merchant_id=merchant.id,
        display_name=merchant.display_name,
        currency=merchant.currency_code.strip(),
        timezone=merchant.timezone,
    )


def _transaction_data(row: Transaction) -> TransactionData:
    return TransactionData(
        transaction_id=row.id,
        occurred_at=row.occurred_at,
        amount=row.amount,
        currency=row.currency_code.strip(),
        status=row.status,
        transaction_type=row.transaction_type,
        payment_method=row.payment_method,
        original_transaction_id=row.original_transaction_id,
        provenance="synthetic_fixture"
        if row.source_type == "synthetic_fixture"
        else "payment_transaction",
    )


def _expense_data(row: Expense, category: ExpenseCategory) -> ExpenseData:
    return ExpenseData(
        expense_id=row.id,
        amount=row.amount,
        currency=row.currency_code.strip(),
        category_id=category.id,
        category_name=category.category_name,
        description=row.description,
        expense_date=row.expense_date,
        provenance=row.source_type,
        created_at=row.created_at,
    )


def _period(value: PeriodQuery | None, *, now: datetime | None = None) -> PeriodInput:
    query = value or PeriodQuery()
    if query.start_date is not None:
        period = PeriodInput(period_start=query.start_date, period_end=query.end_date)
    elif query.period == "previous_month":
        current = resolve_period(PeriodInput(), now=now)
        period = previous_equal_elapsed_period(current)
    else:
        period = PeriodInput()
    try:
        resolve_period(period, now=now)
    except ValueError as exc:
        raise ApiProblem(422, "VALIDATION_ERROR", str(exc), "date_range", "invalid_period") from exc
    return period


def _period_query(start_date: date | None, end_date: date | None) -> PeriodInput | None:
    if (start_date is None) != (end_date is None):
        raise ApiProblem(
            422, "VALIDATION_ERROR", "Both dates must be supplied.", "date_range", "incomplete"
        )
    if start_date is None:
        return None
    result = PeriodInput(period_start=start_date, period_end=end_date)
    try:
        resolve_period(result)
    except ValueError as exc:
        raise ApiProblem(422, "VALIDATION_ERROR", str(exc), "date_range", "invalid_period") from exc
    return result


@router.post(
    "/demo/session", response_model=ApiEnvelope[DemoSessionData], status_code=201, tags=["session"]
)
def create_demo_session(
    body: CreateDemoSessionRequest,
    request: Request,
    response: Response,
    session: Session = Depends(get_session),
) -> ApiEnvelope[DemoSessionData]:
    validate_browser_origin(request)
    merchant = session.get(Merchant, body.merchant_id)
    if merchant is None:
        raise ApiProblem(404, "NOT_FOUND", "The selected demo merchant was not found.")
    token, claims = create_session_token(merchant.id)
    response.set_cookie(
        SESSION_COOKIE_NAME,
        token,
        max_age=SESSION_TTL_SECONDS,
        httponly=True,
        secure=cookie_secure(),
        samesite="lax",
        path="/api/v1",
    )
    return success_envelope(
        DemoSessionData(
            merchant=_merchant_data(merchant),
            csrf_token=claims.csrf_token,
            expires_at=datetime.fromtimestamp(claims.expires_at, UTC),
        ),
        getattr(request.state, "request_id", None),
    )


@router.get("/me", response_model=ApiEnvelope[MeData], tags=["session"])
def me(
    request: Request,
    merchant: Merchant = Depends(get_current_merchant),
) -> ApiEnvelope[MeData]:
    return success_envelope(MeData(merchant=_merchant_data(merchant)), request.state.request_id)


@router.get(
    "/dashboard/summary", response_model=ApiEnvelope[DashboardSummaryData], tags=["dashboard"]
)
def dashboard_summary(
    request: Request,
    period_query: PeriodQuery = Depends(),
    session: Session = Depends(get_session),
    merchant: Merchant = Depends(get_current_merchant),
) -> ApiEnvelope[DashboardSummaryData]:
    period = _period(period_query)
    collections = get_period_summary(session, merchant.id, PeriodSummaryInput(period=period))
    expenses = get_expense_summary(session, merchant.id, ExpenseSummaryInput(period=period))
    data = DashboardSummaryData(
        period=collections.period,
        currency=collections.currency,
        collections=CollectionSummaryData(
            gross_collections=collections.gross_collections,
            refund_total=collections.refund_total,
            reversal_total=collections.reversal_total,
            net_collections=collections.net_collections,
            successful_transaction_count=collections.successful_transaction_count,
            failed_transaction_count=collections.failed_transaction_count,
            pending_transaction_count=collections.pending_transaction_count,
            availability=collections.availability,
            provenance=collections.provenance,
        ),
        recorded_expenses=RecordedExpenseSummaryData(
            total=expenses.recorded_expense_total,
            expense_count=expenses.expense_count,
            availability=expenses.availability,
            provenance=expenses.provenance,
        ),
    )
    return success_envelope(data, request.state.request_id)


@router.get("/transactions", response_model=ApiEnvelope[TransactionListData], tags=["transactions"])
def transactions(
    request: Request,
    query: TransactionListQuery = Depends(),
    session: Session = Depends(get_session),
    merchant: Merchant = Depends(get_current_merchant),
) -> ApiEnvelope[TransactionListData]:
    period = _period_query(query.start_date, query.end_date)
    sort_by, sort_order = query.sort.split(":")
    rows, total = list_transactions(
        session,
        merchant.id,
        start_at=period and period.period_start and resolve_period(period).start_at,
        end_at=period and resolve_period(period).end_at,
        status=query.status.value if query.status else None,
        transaction_type=query.transaction_type.value if query.transaction_type else None,
        limit=query.limit,
        offset=query.offset,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return success_envelope(
        TransactionListData(
            items=[_transaction_data(row) for row in rows],
            pagination=ApiPagination(
                limit=query.limit,
                offset=query.offset,
                total=total,
                has_more=query.offset + len(rows) < total,
            ),
            availability=Availability.AVAILABLE if total else Availability.NO_RECORDS,
        ),
        request.state.request_id,
    )


@router.post("/transactions/import", tags=["transactions"])
async def import_transactions(
    request: Request,
    file: UploadFile,
    session: Session = Depends(get_session),
    merchant: Merchant = Depends(get_current_merchant),
    merchant_session: MerchantSession = Depends(get_merchant_session),
) -> ApiEnvelope[dict[str, object]]:
    require_csrf(request, merchant_session)
    if not file.filename or not file.filename.lower().endswith(".xlsx"):
        raise ApiProblem(
            422, "VALIDATION_ERROR", "Upload an .xlsx Excel workbook.", "file", "invalid_type"
        )
    content = await file.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise ApiProblem(422, "VALIDATION_ERROR", "File exceeds 10 MB.", "file", "too_large")
    try:
        rows = parse_statement(content)
    except (ValueError, zipfile.BadZipFile, KeyError) as exc:
        raise ApiProblem(422, "VALIDATION_ERROR", str(exc), "file", "invalid_workbook") from exc
    accepted = rejected = duplicates = 0
    for row in rows:
        if row.get("error"):
            rejected += 1
            continue
        exists = session.scalar(
            select(Transaction).where(
                Transaction.merchant_id == merchant.id,
                Transaction.source_transaction_id == row["id"],
            )
        )
        if exists:
            duplicates += 1
            continue
        if row["direction"] == "debit":
            rejected += 1
            continue
        session.add(
            Transaction(
                merchant_id=merchant.id,
                source_transaction_id=row["id"],
                occurred_at=row["occurred_at"],
                amount=row["amount"],
                currency_code="INR",
                status=row["status"],
                transaction_type="INCOMING",
                payment_method=row["method"],
                source_type="authorised_import",
                source_record_reference=f"xlsx:{file.filename}:row:{row['row']}",
            )
        )
        accepted += 1
    session.commit()
    return success_envelope(
        {
            "accepted": accepted,
            "rejected": rejected,
            "duplicates": duplicates,
            "rejected_rows": [
                {
                    "row": row["row"],
                    "reason": row.get("error", "Debit rows are not imported as collections."),
                }
                for row in rows
                if row.get("error") or row["direction"] == "debit"
            ],
        },
        request.state.request_id,
    )


@router.get(
    "/transactions/{transaction_id}",
    response_model=ApiEnvelope[TransactionData],
    tags=["transactions"],
)
def transaction_detail(
    transaction_id: UUID,
    request: Request,
    session: Session = Depends(get_session),
    merchant: Merchant = Depends(get_current_merchant),
) -> ApiEnvelope[TransactionData]:
    row = get_transaction(session, merchant.id, transaction_id)
    if row is None:
        raise ApiProblem(404, "NOT_FOUND", "The transaction was not found.")
    return success_envelope(_transaction_data(row), request.state.request_id)


@router.get("/expenses", response_model=ApiEnvelope[ExpenseListData], tags=["expenses"])
def expenses(
    request: Request,
    query: ExpenseListQuery = Depends(),
    session: Session = Depends(get_session),
    merchant: Merchant = Depends(get_current_merchant),
) -> ApiEnvelope[ExpenseListData]:
    _period_query(query.start_date, query.end_date)
    sort_by, sort_order = query.sort.split(":")
    rows, total = list_expenses(
        session,
        merchant.id,
        start_date=query.start_date,
        end_date=query.end_date,
        category_id=query.category_id,
        limit=query.limit,
        offset=query.offset,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return success_envelope(
        ExpenseListData(
            items=[_expense_data(row, category) for row, category in rows],
            pagination=ApiPagination(
                limit=query.limit,
                offset=query.offset,
                total=total,
                has_more=query.offset + len(rows) < total,
            ),
            availability=Availability.AVAILABLE if total else Availability.NO_RECORDS,
        ),
        request.state.request_id,
    )


@router.post(
    "/expenses", response_model=ApiEnvelope[ExpenseData], status_code=201, tags=["expenses"]
)
def create_expense(
    body: CreateExpenseRequest,
    request: Request,
    response: Response,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=100),
    session: Session = Depends(get_session),
    merchant_session: MerchantSession = Depends(get_merchant_session),
    merchant: Merchant = Depends(get_current_merchant),
) -> ApiEnvelope[ExpenseData]:
    validate_browser_origin(request)
    require_csrf(request, merchant_session)
    category = get_expense_category(session, body.category_id)
    if category is None:
        raise ApiProblem(
            422,
            "VALIDATION_ERROR",
            "An active expense category is required.",
            "category_id",
            "unknown_or_inactive",
        )
    existing = get_expense_by_idempotency_key(session, merchant.id, idempotency_key)
    if existing is not None:
        if not _same_expense(existing, body):
            raise ApiProblem(
                409,
                "IDEMPOTENCY_CONFLICT",
                "This idempotency key was already used with a different request.",
            )
        existing_category = session.get(ExpenseCategory, existing.category_id)
        response.status_code = 200
        return success_envelope(
            _expense_data(existing, existing_category), request.state.request_id
        )

    row = Expense(
        merchant_id=merchant.id,
        category_id=category.id,
        amount=body.amount_decimal,
        currency_code=merchant.currency_code,
        expense_date=body.expense_date,
        description=body.description,
        source_type="merchant_entered",
        idempotency_key=idempotency_key,
    )
    session.add(row)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raced = get_expense_by_idempotency_key(session, merchant.id, idempotency_key)
        if raced is None:
            raise ApiProblem(
                409, "CONFLICT", "The expense could not be saved due to a conflicting record."
            ) from exc
        if not _same_expense(raced, body):
            raise ApiProblem(
                409,
                "IDEMPOTENCY_CONFLICT",
                "This idempotency key was already used with a different request.",
            ) from exc
        response.status_code = 200
        return success_envelope(_expense_data(raced, category), request.state.request_id)
    session.refresh(row)
    return success_envelope(_expense_data(row, category), request.state.request_id)


def _same_expense(row: Expense, body: CreateExpenseRequest) -> bool:
    return (
        row.amount == body.amount_decimal
        and row.currency_code.strip() == body.currency
        and row.category_id == body.category_id
        and row.expense_date == body.expense_date
        and row.description == body.description
    )


@router.get(
    "/expenses/categories", response_model=ApiEnvelope[ExpenseCategoriesData], tags=["expenses"]
)
def expense_categories(
    request: Request,
    session: Session = Depends(get_session),
    _merchant: Merchant = Depends(get_current_merchant),
) -> ApiEnvelope[ExpenseCategoriesData]:
    items = [
        ExpenseCategoryData(
            category_id=row.id,
            category_key=row.category_key,
            name=row.category_name,
            is_active=row.is_active,
            display_order=row.display_order,
        )
        for row in list_expense_categories(session)
    ]
    return success_envelope(ExpenseCategoriesData(items=items), request.state.request_id)


@router.get(
    "/analytics/expense-breakdown",
    response_model=ApiEnvelope[ExpenseBreakdownData],
    tags=["analytics"],
)
def expense_breakdown(
    request: Request,
    query: PeriodQuery = Depends(),
    session: Session = Depends(get_session),
    merchant: Merchant = Depends(get_current_merchant),
) -> ApiEnvelope[ExpenseBreakdownData]:
    result = get_expense_breakdown(
        session, merchant.id, ExpenseBreakdownInput(period=_period(query))
    )
    return success_envelope(
        ExpenseBreakdownData.model_validate(result.model_dump()), request.state.request_id
    )


@router.get("/analytics/compare", response_model=ApiEnvelope[CompareData], tags=["analytics"])
def analytics_compare(
    request: Request,
    query: CompareQuery = Depends(),
    session: Session = Depends(get_session),
    merchant: Merchant = Depends(get_current_merchant),
):
    now = datetime.now(UTC)
    current = _query_period(
        query.current_period, query.current_start_date, query.current_end_date, now
    )
    comparison = _query_period(
        query.comparison_period,
        query.comparison_start_date,
        query.comparison_end_date,
        now,
        default_previous=True,
        current=current,
    )
    result = compare_periods(
        session,
        merchant.id,
        ComparePeriodsInput(
            metric=query.metric,
            current_period=current,
            comparison_period=comparison,
        ),
    )
    return success_envelope(
        CompareData.model_validate(result.model_dump()), request.state.request_id
    )


def _query_period(
    named: str | None,
    start: date | None,
    end: date | None,
    now: datetime,
    *,
    default_previous: bool = False,
    current: PeriodInput | None = None,
) -> PeriodInput:
    if start is not None:
        period = PeriodInput(period_start=start, period_end=end)
    elif named == "previous_month" or (named is None and default_previous):
        resolved = resolve_period(current or PeriodInput(), now=now)
        period = previous_equal_elapsed_period(resolved)
    else:
        period = PeriodInput()
    try:
        resolve_period(period, now=now)
    except ValueError as exc:
        raise ApiProblem(422, "VALIDATION_ERROR", str(exc), "period", "invalid_period") from exc
    return period

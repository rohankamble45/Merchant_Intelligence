import re
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.schemas.analytics import (
    Availability,
    ComparePeriodsOutput,
    ComparisonMetric,
    ExpenseBreakdownOutput,
    PeriodInput,
    ResolvedPeriod,
)


class MerchantData(BaseModel):
    merchant_id: UUID
    display_name: str
    currency: str
    timezone: str


class MeData(BaseModel):
    merchant: MerchantData


class CreateDemoSessionRequest(BaseModel):
    merchant_id: UUID

    model_config = ConfigDict(extra="forbid")


class DemoSessionData(BaseModel):
    merchant: MerchantData
    csrf_token: str
    expires_at: datetime


class ApiPagination(BaseModel):
    limit: int
    offset: int
    total: int
    has_more: bool


class TransactionStatus(StrEnum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    PENDING = "PENDING"
    REFUNDED = "REFUNDED"
    PARTIALLY_REFUNDED = "PARTIALLY_REFUNDED"
    REVERSED = "REVERSED"
    UNKNOWN = "UNKNOWN"


class TransactionType(StrEnum):
    INCOMING = "INCOMING"
    REFUND = "REFUND"
    REVERSAL = "REVERSAL"


class TransactionData(BaseModel):
    transaction_id: UUID
    occurred_at: datetime
    amount: Decimal
    currency: str
    status: TransactionStatus
    transaction_type: TransactionType | None
    payment_method: str | None
    original_transaction_id: UUID | None
    provenance: Literal["payment_transaction", "synthetic_fixture"]


class TransactionListData(BaseModel):
    items: list[TransactionData]
    pagination: ApiPagination
    availability: Availability


class ExpenseData(BaseModel):
    expense_id: UUID
    amount: Decimal
    currency: str
    category_id: UUID
    category_name: str
    description: str | None
    expense_date: date
    provenance: Literal["merchant_entered", "synthetic_fixture"]
    created_at: datetime


class ExpenseListData(BaseModel):
    items: list[ExpenseData]
    pagination: ApiPagination
    availability: Availability


class CreateExpenseRequest(BaseModel):
    amount: str
    currency: Literal["INR"]
    category_id: UUID
    expense_date: date
    description: str | None = Field(default=None, max_length=500)

    model_config = ConfigDict(extra="forbid")

    @field_validator("amount", mode="before")
    @classmethod
    def amount_is_decimal_string(cls, value: object) -> str:
        if not isinstance(value, str):
            raise ValueError("amount_must_be_a_decimal_string")
        if not re.fullmatch(r"(?:0|[1-9][0-9]{0,11})\.[0-9]{2}", value):
            raise ValueError("amount_must_have_two_fractional_digits_and_fit_numeric_14_2")
        if Decimal(value) <= 0:
            raise ValueError("amount_must_be_positive")
        return value

    @property
    def amount_decimal(self) -> Decimal:
        return Decimal(self.amount)


class ExpenseCategoryData(BaseModel):
    category_id: UUID
    category_key: str
    name: str
    is_active: bool
    display_order: int


class ExpenseCategoriesData(BaseModel):
    items: list[ExpenseCategoryData]


class CollectionSummaryData(BaseModel):
    gross_collections: Decimal
    refund_total: Decimal
    reversal_total: Decimal
    net_collections: Decimal
    successful_transaction_count: int
    failed_transaction_count: int
    pending_transaction_count: int
    availability: Availability
    provenance: list[str]


class RecordedExpenseSummaryData(BaseModel):
    total: Decimal
    expense_count: int
    availability: Availability
    provenance: list[str]


class DashboardSummaryData(BaseModel):
    period: ResolvedPeriod
    currency: str
    collections: CollectionSummaryData
    recorded_expenses: RecordedExpenseSummaryData


class ExpenseBreakdownData(ExpenseBreakdownOutput):
    pass


class CompareData(ComparePeriodsOutput):
    pass


class PeriodQuery(BaseModel):
    period: Literal["current_month", "previous_month"] | None = None
    start_date: date | None = None
    end_date: date | None = None

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def period_forms_are_exclusive(self) -> "PeriodQuery":
        if self.period is not None and (self.start_date is not None or self.end_date is not None):
            raise ValueError("period_and_custom_dates_are_mutually_exclusive")
        if (self.start_date is None) != (self.end_date is None):
            raise ValueError("start_date_and_end_date_must_be_provided_together")
        return self


class TransactionListQuery(BaseModel):
    start_date: date | None = None
    end_date: date | None = None
    status: TransactionStatus | None = None
    transaction_type: TransactionType | None = None
    limit: int = Field(default=25, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
    sort: Literal[
        "occurred_at:asc",
        "occurred_at:desc",
        "amount:asc",
        "amount:desc",
    ] = "occurred_at:desc"

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def date_range_is_complete(self) -> "TransactionListQuery":
        if (self.start_date is None) != (self.end_date is None):
            raise ValueError("start_date_and_end_date_must_be_provided_together")
        return self


class ExpenseListQuery(BaseModel):
    start_date: date | None = None
    end_date: date | None = None
    category_id: UUID | None = None
    limit: int = Field(default=25, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
    sort: Literal[
        "expense_date:asc",
        "expense_date:desc",
        "created_at:asc",
        "created_at:desc",
        "amount:asc",
        "amount:desc",
    ] = "expense_date:desc"

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def date_range_is_complete(self) -> "ExpenseListQuery":
        if (self.start_date is None) != (self.end_date is None):
            raise ValueError("start_date_and_end_date_must_be_provided_together")
        return self


class CompareQuery(BaseModel):
    metric: ComparisonMetric
    current_period: Literal["current_month", "previous_month"] | None = None
    comparison_period: Literal["current_month", "previous_month"] | None = None
    current_start_date: date | None = None
    current_end_date: date | None = None
    comparison_start_date: date | None = None
    comparison_end_date: date | None = None

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_period_pairs(self) -> "CompareQuery":
        if (self.current_start_date is None) != (self.current_end_date is None):
            raise ValueError("current_start_date_and_current_end_date_must_be_provided_together")
        if (self.comparison_start_date is None) != (self.comparison_end_date is None):
            raise ValueError(
                "comparison_start_date_and_comparison_end_date_must_be_provided_together"
            )
        if self.current_period and self.current_start_date is not None:
            raise ValueError("current_period_and_current_custom_dates_are_mutually_exclusive")
        if self.comparison_period and self.comparison_start_date is not None:
            raise ValueError("comparison_period_and_comparison_custom_dates_are_mutually_exclusive")
        return self


def custom_period_input(start_date: date, end_date: date) -> PeriodInput:
    return PeriodInput(period_start=start_date, period_end=end_date)


def reporting_period_for_current_month() -> PeriodInput:
    return PeriodInput()

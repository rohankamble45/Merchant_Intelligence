from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

REPORTING_TIMEZONE = "Asia/Kolkata"
MAX_PERIOD_DAYS = 366


class Availability(StrEnum):
    AVAILABLE = "available"
    NO_RECORDS = "no_records"
    PARTIAL = "partial"
    UNAVAILABLE = "unavailable"


class PeriodInput(BaseModel):
    period_start: date | None = None
    period_end: date | None = None

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def require_both_or_neither(self) -> "PeriodInput":
        if (self.period_start is None) != (self.period_end is None):
            raise ValueError("period_start and period_end must be provided together")
        return self


class ResolvedPeriod(BaseModel):
    start_date: date
    end_date: date
    timezone: str = REPORTING_TIMEZONE
    start_at: datetime
    end_at: datetime
    boundary: Literal["start_inclusive_end_exclusive"] = "start_inclusive_end_exclusive"
    duration_days: int = Field(ge=1, le=MAX_PERIOD_DAYS)

    model_config = ConfigDict(frozen=True)


class AnalyticsInput(BaseModel):
    period: PeriodInput = Field(default_factory=PeriodInput)

    model_config = ConfigDict(extra="forbid")


class PeriodSummaryInput(AnalyticsInput):
    pass


class ExpenseSummaryInput(AnalyticsInput):
    pass


class ExpenseBreakdownInput(AnalyticsInput):
    pass


class ComparisonMetric(StrEnum):
    COLLECTIONS = "collections"
    RECORDED_EXPENSES = "recorded_expenses"
    SUCCESSFUL_TRANSACTION_COUNT = "successful_transaction_count"


class ComparePeriodsInput(BaseModel):
    metric: ComparisonMetric
    current_period: PeriodInput
    comparison_period: PeriodInput

    model_config = ConfigDict(extra="forbid")


class AnalyticsResult(BaseModel):
    period: ResolvedPeriod
    currency: str
    availability: Availability
    provenance: list[str]
    excluded_record_count: int = Field(ge=0)


class PeriodSummaryOutput(AnalyticsResult):
    gross_collections: Decimal
    refund_total: Decimal
    reversal_total: Decimal
    net_collections: Decimal
    successful_transaction_count: int = Field(ge=0)
    failed_transaction_count: int = Field(ge=0)
    pending_transaction_count: int = Field(ge=0)
    transaction_record_count: int = Field(ge=0)


class ExpenseSummaryOutput(AnalyticsResult):
    recorded_expense_total: Decimal
    expense_count: int = Field(ge=0)


class ExpenseCategoryTotal(BaseModel):
    category_id: UUID
    category_key: str
    category_name: str
    display_order: int
    amount: Decimal
    expense_count: int = Field(ge=1)


class ExpenseBreakdownOutput(ExpenseSummaryOutput):
    categories: list[ExpenseCategoryTotal]


class ComparisonValue(BaseModel):
    value: Decimal | int
    availability: Availability
    provenance: list[str]


class ComparisonPeriodPair(BaseModel):
    current: ResolvedPeriod
    comparison: ResolvedPeriod


class ComparePeriodsOutput(BaseModel):
    metric: ComparisonMetric
    currency: str | None
    periods: ComparisonPeriodPair
    current: ComparisonValue
    comparison: ComparisonValue
    absolute_change: Decimal | int | None
    percentage_change: Decimal | None
    percentage_change_reason: str | None = None

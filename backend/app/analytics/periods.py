from calendar import monthrange
from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

from app.schemas.analytics import (
    MAX_PERIOD_DAYS,
    REPORTING_TIMEZONE,
    PeriodInput,
    ResolvedPeriod,
)


def resolve_period(
    period: PeriodInput,
    *,
    now: datetime | None = None,
) -> ResolvedPeriod:
    """Resolve inclusive local dates to a half-open, timezone-aware instant range."""
    timezone = ZoneInfo(REPORTING_TIMEZONE)
    reference = now or datetime.now(UTC)
    if reference.tzinfo is None or reference.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    local_now = reference.astimezone(timezone)
    today = local_now.date()

    if period.period_start is None:
        start_date = today.replace(day=1)
        end_date = today
        start_at = datetime.combine(start_date, time.min, timezone)
        end_at = local_now
    else:
        start_date = period.period_start
        end_date = period.period_end
        assert end_date is not None
        if end_date > today:
            raise ValueError("period_end cannot be in the future")
        start_at = datetime.combine(start_date, time.min, timezone)
        end_at = datetime.combine(end_date + timedelta(days=1), time.min, timezone)

    if end_date < start_date:
        raise ValueError("period_end must not be earlier than period_start")
    duration_days = (end_date - start_date).days + 1
    if duration_days > MAX_PERIOD_DAYS:
        raise ValueError(f"period cannot exceed {MAX_PERIOD_DAYS} inclusive days")
    if end_at < start_at:
        raise ValueError("resolved period cannot end before it starts")

    return ResolvedPeriod(
        start_date=start_date,
        end_date=end_date,
        timezone=REPORTING_TIMEZONE,
        start_at=start_at.astimezone(UTC),
        end_at=end_at.astimezone(UTC),
        duration_days=duration_days,
    )


def previous_equal_elapsed_period(current: ResolvedPeriod) -> PeriodInput:
    """Resolve the approved previous-month or equal-length custom comparison range."""
    if current.start_date.day == 1 and current.start_date.month == current.end_date.month:
        previous_month_end = current.start_date - timedelta(days=1)
        previous_month_start = previous_month_end.replace(day=1)
        previous_last_day = monthrange(previous_month_end.year, previous_month_end.month)[1]
        previous_end = previous_month_start.replace(
            day=min(current.end_date.day, previous_last_day)
        )
        return PeriodInput(period_start=previous_month_start, period_end=previous_end)
    end = current.start_date - timedelta(days=1)
    start = end - timedelta(days=current.duration_days - 1)
    return PeriodInput(period_start=start, period_end=end)

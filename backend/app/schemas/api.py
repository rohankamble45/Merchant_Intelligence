from datetime import UTC, datetime
from typing import Generic, Literal, TypeVar
from uuid import uuid4

from pydantic import BaseModel, Field

T = TypeVar("T")


class ApiErrorDetail(BaseModel):
    field: str
    issue: str


class ApiError(BaseModel):
    code: str
    message: str
    details: list[ApiErrorDetail] = Field(default_factory=list)
    retryable: bool


class ApiMeta(BaseModel):
    generated_at: datetime


class ApiEnvelope(BaseModel, Generic[T]):
    contract_version: Literal["0.1"] = "0.1"
    request_id: str
    status: Literal["success", "error"]
    data: T | None
    error: ApiError | None
    meta: ApiMeta


class HealthData(BaseModel):
    status: Literal["healthy"] = "healthy"
    service: Literal["merchant-intelligence-api"] = "merchant-intelligence-api"


def success_envelope(data: T, request_id: str | None = None) -> ApiEnvelope[T]:
    return ApiEnvelope(
        request_id=request_id or str(uuid4()),
        status="success",
        data=data,
        error=None,
        meta=ApiMeta(generated_at=datetime.now(UTC)),
    )


def error_envelope(
    code: str,
    message: str,
    *,
    request_id: str,
    details: list[ApiErrorDetail] | None = None,
    retryable: bool = False,
) -> ApiEnvelope[dict[str, object]]:
    return ApiEnvelope(
        request_id=request_id,
        status="error",
        data=None,
        error=ApiError(
            code=code,
            message=message,
            details=details or [],
            retryable=retryable,
        ),
        meta=ApiMeta(generated_at=datetime.now(UTC)),
    )

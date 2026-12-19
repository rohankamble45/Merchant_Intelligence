from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.routes import router
from app.core.auth import allowed_origins
from app.core.errors import ApiProblem
from app.schemas.api import (
    ApiEnvelope,
    ApiErrorDetail,
    HealthData,
    error_envelope,
    success_envelope,
)

app = FastAPI(title="Paytm Merchant Intelligence API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=sorted(allowed_origins()),
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Idempotency-Key", "X-CSRF-Token"],
    expose_headers=["X-Request-ID"],
)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    request_id = str(uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(ApiProblem)
async def api_problem_handler(request: Request, exc: ApiProblem) -> JSONResponse:
    details = []
    if exc.field and exc.issue:
        details = [ApiErrorDetail(field=exc.field, issue=exc.issue)]
    return JSONResponse(
        status_code=exc.status_code,
        content=error_envelope(
            exc.code,
            exc.message,
            request_id=getattr(request.state, "request_id", str(uuid4())),
            details=details,
            retryable=exc.retryable,
        ).model_dump(mode="json"),
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    details = [
        ApiErrorDetail(
            field=".".join(str(part) for part in error["loc"] if part != "query"),
            issue=str(error["type"]),
        )
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content=error_envelope(
            "VALIDATION_ERROR",
            "The request did not satisfy the API contract.",
            request_id=getattr(request.state, "request_id", str(uuid4())),
            details=details,
        ).model_dump(mode="json"),
    )


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    status = exc.status_code
    code, message = (
        ("NOT_FOUND", "The requested resource was not found.")
        if status == 404
        else ("HTTP_ERROR", "The request could not be completed.")
    )
    return JSONResponse(
        status_code=status,
        content=error_envelope(
            code, message, request_id=getattr(request.state, "request_id", str(uuid4()))
        ).model_dump(mode="json"),
    )


@app.exception_handler(SQLAlchemyError)
async def database_error_handler(request: Request, _exc: SQLAlchemyError) -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content=error_envelope(
            "DEPENDENCY_UNAVAILABLE",
            "The data service is temporarily unavailable.",
            request_id=getattr(request.state, "request_id", str(uuid4())),
            retryable=True,
        ).model_dump(mode="json"),
    )


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, _exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content=error_envelope(
            "INTERNAL_ERROR",
            "An unexpected error occurred.",
            request_id=getattr(request.state, "request_id", str(uuid4())),
            retryable=True,
        ).model_dump(mode="json"),
    )


@app.get("/api/v1/health", tags=["health"])
def health_check(request: Request) -> ApiEnvelope[HealthData]:
    return success_envelope(HealthData(), request.state.request_id)


app.include_router(router)

import os

import pytest
from analytics_golden import MA, MB, RENT, records
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.db.session import get_session
from app.main import app


@pytest.fixture()
def api_client():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.fail("TEST_DATABASE_URL must point to a dedicated local PostgreSQL test database.")
    url = make_url(database_url)
    if (
        url.get_backend_name() != "postgresql"
        or url.host not in {"localhost", "127.0.0.1", "::1"}
        or "test" not in (url.database or "").lower()
    ):
        pytest.fail("Refusing API tests outside a local PostgreSQL test database.")

    engine = create_engine(database_url, pool_pre_ping=True)
    connection = engine.connect()
    outer = connection.begin()
    session = Session(
        bind=connection, expire_on_commit=False, join_transaction_mode="create_savepoint"
    )
    session.add_all(records())
    session.flush()

    def override_session():
        yield session

    app.dependency_overrides[get_session] = override_session

    client = TestClient(app)
    try:
        yield client
    finally:
        client.close()
        app.dependency_overrides.clear()
        session.close()
        if outer.is_active:
            outer.rollback()
        connection.close()
        engine.dispose()


def test_session_identity_and_protected_reads(api_client):
    response = api_client.post("/api/v1/demo/session", json={"merchant_id": str(MA)})
    assert response.status_code == 201
    assert response.headers.get("set-cookie", "").find("HttpOnly") >= 0
    assert response.headers.get("x-request-id") == response.json()["request_id"]
    csrf = response.json()["data"]["csrf_token"]

    me = api_client.get("/api/v1/me")
    assert me.status_code == 200
    assert me.json()["data"]["merchant"]["merchant_id"] == str(MA)

    tx = api_client.get(
        "/api/v1/transactions", params={"start_date": "2026-01-01", "end_date": "2026-01-31"}
    )
    assert tx.status_code == 200
    assert tx.json()["data"]["pagination"]["total"] == 4
    assert all(item["provenance"] == "synthetic_fixture" for item in tx.json()["data"]["items"])

    first_transaction = api_client.get("/api/v1/transactions/10000000-0000-4000-8000-000000000001")
    assert first_transaction.status_code == 200
    missing_transaction = api_client.get(
        "/api/v1/transactions/ffffffff-ffff-4fff-8fff-ffffffffffff"
    )
    assert missing_transaction.status_code == 404

    not_owned = api_client.get("/api/v1/transactions/20000000-0000-4000-8000-000000000001")
    assert not_owned.status_code == 404
    assert not_owned.json()["error"]["code"] == "NOT_FOUND"

    dashboard = api_client.get(
        "/api/v1/dashboard/summary", params={"start_date": "2026-01-01", "end_date": "2026-01-31"}
    )
    assert dashboard.status_code == 200
    assert dashboard.json()["data"]["collections"]["net_collections"] == "3500.00"
    assert "profit" not in str(dashboard.json()).lower()

    expenses = api_client.get(
        "/api/v1/expenses", params={"start_date": "2026-01-01", "end_date": "2026-01-31"}
    )
    assert expenses.status_code == 200
    assert expenses.json()["data"]["pagination"]["total"] == 2
    categories = api_client.get("/api/v1/expenses/categories")
    assert categories.status_code == 200
    assert categories.json()["data"]["items"]
    breakdown = api_client.get(
        "/api/v1/analytics/expense-breakdown",
        params={"start_date": "2026-01-01", "end_date": "2026-01-31"},
    )
    assert breakdown.status_code == 200
    assert breakdown.json()["data"]["recorded_expense_total"] == "700.00"
    compare = api_client.get(
        "/api/v1/analytics/compare",
        params={
            "metric": "collections",
            "current_start_date": "2026-02-01",
            "current_end_date": "2026-02-28",
            "comparison_start_date": "2026-01-01",
            "comparison_end_date": "2026-01-31",
        },
    )
    assert compare.status_code == 200

    created = api_client.post(
        "/api/v1/expenses",
        headers={"X-CSRF-Token": csrf, "Idempotency-Key": "api-test-expense-001"},
        json={
            "amount": "12.30",
            "currency": "INR",
            "category_id": str(RENT),
            "expense_date": "2026-01-20",
            "description": "Demo rent",
        },
    )
    assert created.status_code == 201
    assert created.json()["data"]["amount"] == "12.30"
    replay = api_client.post(
        "/api/v1/expenses",
        headers={"X-CSRF-Token": csrf, "Idempotency-Key": "api-test-expense-001"},
        json={
            "amount": "12.30",
            "currency": "INR",
            "category_id": str(RENT),
            "expense_date": "2026-01-20",
            "description": "Demo rent",
        },
    )
    assert replay.status_code == 200
    conflict = api_client.post(
        "/api/v1/expenses",
        headers={"X-CSRF-Token": csrf, "Idempotency-Key": "api-test-expense-001"},
        json={
            "amount": "12.31",
            "currency": "INR",
            "category_id": str(RENT),
            "expense_date": "2026-01-20",
        },
    )
    assert conflict.status_code == 409


def test_api_auth_validation_and_openapi(api_client):
    api_client.cookies.clear()
    unauthorized = api_client.get("/api/v1/transactions")
    assert unauthorized.status_code == 401
    assert unauthorized.json()["status"] == "error"

    demo = api_client.post("/api/v1/demo/session", json={"merchant_id": str(MB)})
    assert demo.status_code == 201
    invalid = api_client.get("/api/v1/transactions", params={"limit": 101})
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "VALIDATION_ERROR"
    bad_date = api_client.get(
        "/api/v1/transactions", params={"start_date": "2027-01-01", "end_date": "2027-01-02"}
    )
    assert bad_date.status_code == 422
    csrf_missing = api_client.post(
        "/api/v1/expenses",
        headers={"Idempotency-Key": "missing-csrf"},
        json={
            "amount": "1.00",
            "currency": "INR",
            "category_id": str(RENT),
            "expense_date": "2026-01-20",
        },
    )
    assert csrf_missing.status_code == 403

    schema = app.openapi()
    assert "/api/v1/demo/session" in schema["paths"]
    assert "/api/v1/assistant" not in schema["paths"]
    assert schema["paths"]["/api/v1/expenses"]["post"]["responses"]["201"]

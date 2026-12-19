import asyncio

from httpx import ASGITransport, AsyncClient

from app.main import app


def test_health_endpoint_returns_contract_envelope() -> None:
    async def get_health():
        transport = ASGITransport(app=app)
        async with AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            return await client.get("/api/v1/health")

    response = asyncio.run(get_health())

    assert response.status_code == 200
    body = response.json()
    assert body["contract_version"] == "0.1"
    assert body["status"] == "success"
    assert body["data"] == {
        "status": "healthy",
        "service": "merchant-intelligence-api",
    }
    assert body["error"] is None
    assert body["request_id"]
    assert body["meta"]["generated_at"]


def test_openapi_documents_health_envelope_schema() -> None:
    operation = app.openapi()["paths"]["/api/v1/health"]["get"]
    schema = operation["responses"]["200"]["content"]["application/json"]["schema"]

    assert schema["$ref"].startswith("#/components/schemas/ApiEnvelope_HealthData_")

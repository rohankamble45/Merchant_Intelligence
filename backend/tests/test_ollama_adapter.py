import asyncio
import json

import httpx
import pytest

from app.ai.ollama_adapter import AssistantText, OllamaAdapter, OllamaError


def test_adapter_returns_validated_structured_response():
    async def handler(request):
        body = json.loads(request.content)
        assert body["format"]["type"] == "object"
        assert "tools" not in body
        assert "sql" not in body["prompt"].lower()
        return httpx.Response(
            200,
            json={
                "response": (
                    '{"status":"unsupported","answer":"Forecasting is unavailable.",'
                    '"limitations":[]} '
                )
            },
        )

    adapter = OllamaAdapter(base_url="http://ollama.test", model="fixture", timeout=1)
    adapter._client_factory = lambda: httpx.AsyncClient(transport=httpx.MockTransport(handler))
    assert asyncio.run(adapter.generate("Can you forecast?")) == AssistantText(
        status="unsupported", answer="Forecasting is unavailable.", limitations=[]
    )


@pytest.mark.parametrize(
    ("handler", "code"),
    [
        (httpx.ConnectError("offline"), "unavailable"),
        (httpx.ReadTimeout("slow"), "timeout"),
        (httpx.Response(500), "model_error"),
        (
            httpx.Response(
                200, json={"response": '{"status":"ok","answer":"bad","extra":1}'}
            ),
            "invalid_response",
        ),
    ],
)
def test_adapter_maps_runtime_and_validation_failures(handler, code):
    async def send(_request):
        if isinstance(handler, Exception):
            raise handler
        return handler

    adapter = OllamaAdapter(base_url="http://ollama.test", model="fixture", timeout=1)
    adapter._client_factory = lambda: httpx.AsyncClient(transport=httpx.MockTransport(send))
    with pytest.raises(OllamaError) as error:
        asyncio.run(adapter.generate("Hello"))
    assert error.value.code == code


def test_question_length_is_bounded():
    adapter = OllamaAdapter()
    with pytest.raises(ValueError):
        asyncio.run(adapter.generate("x" * 2001))

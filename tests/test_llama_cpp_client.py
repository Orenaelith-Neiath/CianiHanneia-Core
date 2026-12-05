import asyncio
import json

import httpx
import pytest

from ciani.config.settings import InferenceSettings
from ciani.errors import InferenceError
from ciani.inference import ChatMessage, GenerationRequest, LlamaCppClient, Role

REQUEST = GenerationRequest(messages=(ChatMessage(role=Role.USER, content="hola"),))


def make_client(handler) -> LlamaCppClient:
    http = httpx.AsyncClient(
        transport=httpx.MockTransport(handler), base_url="http://test"
    )
    return LlamaCppClient(InferenceSettings(), http_client=http)


def test_generate_returns_text_and_usage():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": "hola!"}}],
                "usage": {"prompt_tokens": 3, "completion_tokens": 2},
            },
        )

    result = asyncio.run(make_client(handler).generate(REQUEST))
    assert result.text == "hola!"
    assert result.completion_tokens == 2


def test_server_error_becomes_inference_error():
    client = make_client(lambda request: httpx.Response(500))
    with pytest.raises(InferenceError):
        asyncio.run(client.generate(REQUEST))


def test_unexpected_body_becomes_inference_error():
    client = make_client(lambda request: httpx.Response(200, json={"otra": "cosa"}))
    with pytest.raises(InferenceError):
        asyncio.run(client.generate(REQUEST))


def test_thinking_is_disabled_by_default():
    sent = {}

    def handler(request: httpx.Request) -> httpx.Response:
        sent.update(json.loads(request.content))
        return httpx.Response(200, json={"choices": [{"message": {"content": "ok"}}]})

    asyncio.run(make_client(handler).generate(REQUEST))
    assert sent["chat_template_kwargs"] == {"enable_thinking": False}

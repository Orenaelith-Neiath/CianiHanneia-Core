from fastapi.testclient import TestClient

from ciani.api.app import create_app
from ciani.api.routes import get_conversation_service
from ciani.conversation import ConversationService
from ciani.errors import InferenceError
from ciani.identity import builtin_identities
from ciani.inference import GenerationRequest, GenerationResult


class FakeGenerator:
    async def generate(self, request: GenerationRequest) -> GenerationResult:
        return GenerationResult(text="respuesta falsa")


class FailingGenerator:
    async def generate(self, request: GenerationRequest) -> GenerationResult:
        raise InferenceError("servidor caído")


def make_client(generator) -> TestClient:
    app = create_app()
    app.dependency_overrides[get_conversation_service] = lambda: ConversationService(
        generator, builtin_identities()
    )
    return TestClient(app)


def test_health():
    response = make_client(FakeGenerator()).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_returns_reply():
    response = make_client(FakeGenerator()).post("/chat", json={"text": "hola"})
    assert response.status_code == 200
    assert response.json() == {"reply": "respuesta falsa"}


def test_chat_rejects_empty_text():
    response = make_client(FakeGenerator()).post("/chat", json={"text": ""})
    assert response.status_code == 422


def test_inference_failure_becomes_502():
    response = make_client(FailingGenerator()).post("/chat", json={"text": "hola"})
    assert response.status_code == 502

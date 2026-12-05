import asyncio

from ciani.conversation import ConversationService
from ciani.inference import GenerationRequest, GenerationResult, Role


class FakeGenerator:
    """Cumple TextGenerator sin heredar de nada: basta con tener generate()."""

    def __init__(self) -> None:
        self.received: GenerationRequest | None = None

    async def generate(self, request: GenerationRequest) -> GenerationResult:
        self.received = request
        return GenerationResult(text="respuesta falsa")


def test_reply_sends_user_text_and_returns_model_text():
    fake = FakeGenerator()
    reply = asyncio.run(ConversationService(fake).reply("hola"))

    assert reply == "respuesta falsa"
    assert fake.received is not None
    assert fake.received.messages[0].role == Role.USER
    assert fake.received.messages[0].content == "hola"

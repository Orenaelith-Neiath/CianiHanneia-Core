import asyncio

import pytest

from ciani.conversation import ConversationService
from ciani.errors import IdentityNotFoundError
from ciani.identity import Treatment, builtin_identities
from ciani.inference import GenerationRequest, GenerationResult, Role


class FakeGenerator:
    def __init__(self) -> None:
        self.received: GenerationRequest | None = None

    async def generate(self, request: GenerationRequest) -> GenerationResult:
        self.received = request
        return GenerationResult(text="respuesta falsa")


def ask(text="hola", treatment=None) -> tuple[GenerationRequest, str]:
    """Ejecuta el servicio con un generador falso y devuelve lo que recibió."""
    fake = FakeGenerator()
    service = ConversationService(fake, builtin_identities())
    reply = asyncio.run(service.reply(text, treatment))
    assert fake.received is not None
    return fake.received, reply


def test_reply_returns_model_text():
    _, reply = ask()
    assert reply == "respuesta falsa"


def test_request_has_identity_then_user_text():
    request, _ = ask("hola")
    system, user = request.messages
    assert system.role == Role.SYSTEM
    assert user.role == Role.USER
    assert user.content == "hola"


def test_treatment_changes_system_prompt():
    ciani = asyncio.run(builtin_identities().get("ciani"))
    assert ciani is not None
    plain, _ = ask()
    personal, _ = ask(treatment=Treatment.PERSONAL)
    assert plain.messages[0].content == ciani.compose(None)
    assert personal.messages[0].content == ciani.compose(Treatment.PERSONAL)
    assert plain.messages[0].content != personal.messages[0].content


def test_unknown_identity_raises():
    service = ConversationService(FakeGenerator(), builtin_identities(), "nadie")
    with pytest.raises(IdentityNotFoundError):
        asyncio.run(service.reply("hola"))

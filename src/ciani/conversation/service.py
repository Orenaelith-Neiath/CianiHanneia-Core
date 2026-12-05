from ciani.inference import ChatMessage, GenerationRequest, Role, TextGenerator


class ConversationService:
    """Convierte un texto del usuario en una respuesta del modelo.

    Solo conoce la interfaz TextGenerator: no sabe si detrás hay llama.cpp,
    otro motor o un generador falso de pruebas.
    """

    def __init__(self, generator: TextGenerator) -> None:
        self._generator = generator

    async def reply(self, text: str) -> str:
        request = GenerationRequest(
            messages=(ChatMessage(role=Role.USER, content=text),)
        )
        result = await self._generator.generate(request)
        return result.text

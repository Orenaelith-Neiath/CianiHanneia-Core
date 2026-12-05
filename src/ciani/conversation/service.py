from ciani.errors import IdentityNotFoundError
from ciani.identity import IdentityProvider, Treatment
from ciani.inference import ChatMessage, GenerationRequest, Role, TextGenerator


class ConversationService:
    """Convierte un texto del usuario en una respuesta con la identidad de una IA.

    Solo conoce interfaces: no sabe si detrás hay llama.cpp o un generador falso,
    ni si la identidad viene de archivos o de una base de datos.
    """

    def __init__(
        self,
        generator: TextGenerator,
        identities: IdentityProvider,
        identity_id: str = "ciani",
    ) -> None:
        self._generator = generator
        self._identities = identities
        self._identity_id = identity_id

    async def reply(self, text: str, treatment: Treatment | None = None) -> str:
        identity = await self._identities.get(self._identity_id)
        if identity is None:
            raise IdentityNotFoundError(f"No existe la identidad '{self._identity_id}'")
        request = GenerationRequest(
            messages=(
                ChatMessage(role=Role.SYSTEM, content=identity.compose(treatment)),
                ChatMessage(role=Role.USER, content=text),
            )
        )
        result = await self._generator.generate(request)
        return result.text

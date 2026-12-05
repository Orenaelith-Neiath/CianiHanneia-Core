from typing import Protocol

from ciani.inference.schemas import GenerationRequest, GenerationResult


class TextGenerator(Protocol):
    """Contrato: algo que convierte una petición en texto.

    El resto del backend depende de esto, nunca de llama.cpp.
    """

    async def generate(self, request: GenerationRequest) -> GenerationResult: ...

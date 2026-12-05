import asyncio

from ciani.config.settings import Settings
from ciani.inference import ChatMessage, GenerationRequest, LlamaCppClient, Role


async def main() -> None:
    client = LlamaCppClient(Settings().inference)
    try:
        request = GenerationRequest(
            messages=(ChatMessage(role=Role.USER, content="Hola, ¿quién eres?"),),
            max_tokens=128,
        )
        print(await client.generate(request))
    finally:
        await client.aclose()


asyncio.run(main())

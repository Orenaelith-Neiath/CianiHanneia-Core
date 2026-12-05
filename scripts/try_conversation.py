import asyncio

from ciani.config.settings import Settings
from ciani.conversation import ConversationService
from ciani.inference import LlamaCppClient


async def main() -> None:
    client = LlamaCppClient(Settings().inference)
    try:
        service = ConversationService(client)
        print(await service.reply("Dime un dato curioso en una frase."))
    finally:
        await client.aclose()


asyncio.run(main())

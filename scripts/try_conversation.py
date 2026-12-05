import asyncio

from ciani.config.settings import Settings
from ciani.conversation import ConversationService
from ciani.identity import Treatment, builtin_identities
from ciani.inference import LlamaCppClient


async def main() -> None:
    client = LlamaCppClient(Settings().inference)
    try:
        service = ConversationService(client, builtin_identities())
        for treatment in (None, Treatment.WORK, Treatment.PERSONAL):
            print(f"--- trato: {treatment} ---")
            print(await service.reply("Hola, ¿quién eres?", treatment))
            print()
    finally:
        await client.aclose()


asyncio.run(main())

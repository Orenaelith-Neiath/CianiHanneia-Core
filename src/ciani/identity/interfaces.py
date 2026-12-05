from typing import Protocol

from ciani.identity.schemas import Identity


class IdentityProvider(Protocol):
    """Contrato: algo que entrega la identidad de una IA, o None si no la conoce."""

    async def get(self, identity_id: str) -> Identity | None: ...

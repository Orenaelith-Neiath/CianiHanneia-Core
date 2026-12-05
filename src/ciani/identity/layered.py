import logging

from ciani.identity.interfaces import IdentityProvider
from ciani.identity.schemas import Identity

logger = logging.getLogger(__name__)


class LayeredIdentityProvider:
    """Combina un núcleo (código) con una extensión (base de datos).

    - La esencia sale del núcleo; la extensión no puede sobrescribirla.
    - Los tratos y el desarrollo de la extensión tienen prioridad.
    - Si la extensión falla, se usa solo el núcleo.
    """

    def __init__(self, core: IdentityProvider, extension: IdentityProvider) -> None:
        self._core = core
        self._extension = extension

    async def get(self, identity_id: str) -> Identity | None:
        core = await self._core.get(identity_id)
        extension = await self._safe_extension(identity_id)
        if core is None:
            return extension
        if extension is None:
            return core
        return core.model_copy(
            update={
                "treatments": {**core.treatments, **extension.treatments},
                "development": extension.development or core.development,
            }
        )

    async def _safe_extension(self, identity_id: str) -> Identity | None:
        try:
            return await self._extension.get(identity_id)
        except Exception:
            logger.warning(
                "La extensión de identidad falló; se usa el núcleo", exc_info=True
            )
            return None

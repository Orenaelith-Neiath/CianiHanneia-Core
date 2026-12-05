from pathlib import Path

from ciani.identity.schemas import Identity, Treatment

ESSENCE_FILE = "essence.txt"
PROMPT_EXTENSION = ".txt"


class FileIdentityProvider:
    """Carga identidades desde carpetas: <raíz>/<id>/essence.txt y <trato>.txt."""

    def __init__(self, root: Path) -> None:
        self._identities = {
            folder.name: self._load(folder)
            for folder in sorted(root.iterdir())
            if (folder / ESSENCE_FILE).is_file()
        }

    async def get(self, identity_id: str) -> Identity | None:
        return self._identities.get(identity_id)

    @staticmethod
    def _load(folder: Path) -> Identity:
        treatments = {
            treatment: (folder / f"{treatment.value}{PROMPT_EXTENSION}")
            .read_text("utf-8")
            .strip()
            for treatment in Treatment
            if (folder / f"{treatment.value}{PROMPT_EXTENSION}").is_file()
        }
        return Identity(
            id=folder.name,
            essence=(folder / ESSENCE_FILE).read_text("utf-8").strip(),
            treatments=treatments,
        )


def builtin_identities() -> FileIdentityProvider:
    """Identidades que viajan con el código (hoy, solo Ciani)."""
    return FileIdentityProvider(Path(__file__).parent / "data")

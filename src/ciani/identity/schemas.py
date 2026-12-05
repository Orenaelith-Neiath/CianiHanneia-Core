from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class Treatment(StrEnum):
    """Cómo trata la IA a quien le habla. Cada valor tiene un archivo <valor>.md."""

    PERSONAL = "personal"
    WORK = "work"


class Identity(BaseModel):
    """Quién es una IA: esencia fija, tratos y desarrollo con el tiempo."""

    model_config = ConfigDict(frozen=True)

    id: str
    essence: str
    treatments: dict[Treatment, str] = Field(default_factory=dict)
    development: str = ""

    def compose(self, treatment: Treatment | None = None) -> str:
        """Arma el prompt de sistema. Sin trato, solo esencia (y desarrollo)."""
        parts = [self.essence]
        if self.development:
            parts.append(self.development)
        if treatment is not None and treatment in self.treatments:
            parts.append(self.treatments[treatment])
        return "\n\n".join(parts)

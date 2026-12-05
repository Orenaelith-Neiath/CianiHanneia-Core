import httpx

from ciani.config.settings import InferenceSettings
from ciani.errors import InferenceError
from ciani.inference.schemas import GenerationRequest, GenerationResult


class LlamaCppClient:
    """Implementa TextGenerator hablando con llama-server por HTTP."""

    def __init__(
        self,
        settings: InferenceSettings,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        headers: dict[str, str] = {}
        if settings.api_key is not None:
            headers["Authorization"] = f"Bearer {settings.api_key.get_secret_value()}"
        self._http = http_client or httpx.AsyncClient(
            base_url=settings.base_url,
            timeout=settings.timeout_seconds,
            headers=headers,
        )

    async def generate(self, request: GenerationRequest) -> GenerationResult:
        payload = {
            "messages": [
                {"role": m.role.value, "content": m.content} for m in request.messages
            ],
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
            "stream": False,
            "chat_template_kwargs": {"enable_thinking": request.thinking},
        }
        try:
            response = await self._http.post("/v1/chat/completions", json=payload)
            response.raise_for_status()
            data = response.json()
        except httpx.TimeoutException as exc:
            raise InferenceError("El servidor de inferencia tardó demasiado") from exc
        except httpx.HTTPStatusError as exc:
            raise InferenceError(
                f"El servidor de inferencia respondió {exc.response.status_code}"
            ) from exc
        except (httpx.HTTPError, ValueError) as exc:
            raise InferenceError(
                "No se pudo comunicar con el servidor de inferencia"
            ) from exc
        return self._parse(data)

    @staticmethod
    def _parse(data: dict) -> GenerationResult:
        try:
            text = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise InferenceError(
                "Respuesta inesperada del servidor de inferencia"
            ) from exc
        usage = data.get("usage") or {}
        return GenerationResult(
            text=text or "",
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
        )

    async def aclose(self) -> None:
        await self._http.aclose()

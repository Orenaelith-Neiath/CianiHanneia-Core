from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from ciani.api.routes import router
from ciani.config.settings import Settings
from ciani.conversation import ConversationService
from ciani.errors import InferenceError
from ciani.identity import builtin_identities
from ciani.inference import LlamaCppClient


def create_app(settings: Settings | None = None) -> FastAPI:
    """Único lugar donde se crean y conectan las piezas reales."""
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        client = LlamaCppClient(settings.inference)
        app.state.conversation_service = ConversationService(
            client, builtin_identities()
        )
        yield
        await client.aclose()

    app = FastAPI(title="CianiHanneia-Core", lifespan=lifespan)
    app.include_router(router)

    @app.exception_handler(InferenceError)
    async def inference_error_handler(
        request: Request, exc: InferenceError
    ) -> JSONResponse:
        return JSONResponse(status_code=502, content={"detail": str(exc)})

    return app

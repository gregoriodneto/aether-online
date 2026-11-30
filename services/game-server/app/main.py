import os
import socket
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, Request

from .adapters.http import create_router
from .adapters.memory import InMemoryConnectedPlayers
from .application import GameServer


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.started_at = datetime.now(timezone.utc)
    yield


def create_app(server: GameServer | None = None) -> FastAPI:
    if server is None:
        server = GameServer(InMemoryConnectedPlayers())

    app = FastAPI(title="Aether Online Game Server", lifespan=lifespan)
    app.include_router(create_router(server))

    @app.get("/instance")
    async def get_instance(request: Request):
        return {
            "hostname": socket.gethostname(),
            "pid": os.getpid(),
            "started_at": request.app.state.started_at,
        }

    return app


app = create_app()

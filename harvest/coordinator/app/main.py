"""FastAPI application entry point."""
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.router import router
from app.config import settings
from app.database import Base, engine
from app.utils.rate_limit import limiter
from app.websocket.auth_ws import authenticate_websocket
from app.websocket.handlers import dispatch_message
from app.websocket.manager import ws_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events."""
    # Reject insecure JWT secret in non-debug mode
    if not settings.DEBUG and settings.JWT_SECRET == "dev-secret-change-me":
        raise RuntimeError(
            "JWT_SECRET must be changed from the default value in production. "
            "Set a secure JWT_SECRET environment variable or set DEBUG=true for development."
        )

    # Startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    await ws_manager.start_cleanup_task()

    yield

    # Shutdown
    await ws_manager.shutdown()
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    description="Decentralized compute-sharing platform powered by Solana",
    version="0.1.0",
    lifespan=lifespan,
)

# Rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Prometheus metrics
Instrumentator().instrument(app).expose(app)

# Include routers
app.include_router(router, prefix=settings.API_PREFIX)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for node communication."""
    await websocket.accept()

    # Authenticate via token query parameter
    user = await authenticate_websocket(websocket)
    if user is None:
        await websocket.send_json({"type": "error", "data": {"message": "Authentication failed"}})
        await websocket.close(code=4001)
        return

    # Get node_id from query params or first message
    node_id_param = websocket.query_params.get("node_id")
    if node_id_param:
        try:
            node_id = uuid.UUID(node_id_param)
        except ValueError:
            await websocket.send_json({"type": "error", "data": {"message": "Invalid node_id"}})
            await websocket.close(code=4002)
            return
    else:
        # Wait for registration message with node_id
        node_id = uuid.uuid4()

    await ws_manager.connect(websocket, node_id)

    try:
        while True:
            data = await websocket.receive_json()
            message_type = data.get("type", "")
            message_data = data.get("data", {})
            await dispatch_message(node_id, message_type, message_data, websocket)
    except WebSocketDisconnect:
        await ws_manager.disconnect(node_id)
    except Exception:
        await ws_manager.disconnect(node_id)

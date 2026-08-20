from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .api import conversations as conversations_router
from .api import messages as messages_router
from .api import personas as personas_router
from .config import settings
from .core.db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def access_token_guard(request: Request, call_next):
    """单用户访问保护：配置了 ACCESS_TOKEN 时校验 Authorization 头。"""
    if settings.access_token and request.url.path.startswith("/api"):
        token = request.headers.get("authorization", "").removeprefix("Bearer ").strip()
        if token != settings.access_token:
            return JSONResponse(status_code=401, content={"detail": "unauthorized"})
    return await call_next(request)


app.include_router(personas_router.router, prefix="/api")
app.include_router(conversations_router.router, prefix="/api")
app.include_router(messages_router.router, prefix="/api")


@app.get("/api/health")
async def health():
    return {"status": "ok"}

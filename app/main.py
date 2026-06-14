from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base
from app.api.crm import router as crm_router
from app.utils.redis_cache import get_redis


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    r = await get_redis()
    await r.aclose()
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered CRM copilot using LangGraph multi-agent workflows",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(crm_router)


@app.get("/health")
async def health():
    return {"status": "healthy", "service": settings.APP_NAME}

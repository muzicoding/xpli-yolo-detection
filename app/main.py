from fastapi import FastAPI
from app.api.v1.detection import router as detection_router
from app.minio_client import ensure_bucket
from app.database import Base, engine
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时执行的逻辑
    ensure_bucket()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(title="YOLOv11 Detection API")

app.include_router(detection_router)
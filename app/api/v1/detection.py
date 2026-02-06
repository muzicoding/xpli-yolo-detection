import os
import uuid

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.detection import DetectionTask, DetectionResult
from app.schemas.detection import DetectionTaskResponse, DetectionResultBase
from app.services.detection_service import process_detection

from app.database import get_db

# 创建FastAPI路由示例，添加统一前缀和标签，标签是在API文档中的归类
router = APIRouter(prefix="/api/v1/detection", tags=["detection"])

@router.post("/upload")  # file: 类型为 UploadFile，通过 File(...) 从请求中获取上传的文件。 db: 类型为 AsyncSession，通过依赖注入 Depends(get_db()) 获取数据库会话。
async def upload_and_detect(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):

    # 检查文件类型
    if file.content_type not in ["image/jpeg", "image/png"]:
        raise HTTPException(status_code=400, detail="Only JPEG/PNG allowed")

    # 保存上传文件
    upload_dir = "/tmp/uploads"
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, f"{uuid.uuid4()}_{file.filename}")
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # 异步处理（TODO Celery）
    task_id = await process_detection(file_path, db)
    return {"task_id": task_id}

@router.get("/{task_id}", response_model=DetectionTaskResponse)
async def get_detection_result(task_id: str, db: AsyncSession = Depends(get_db)):
    task = (await db.execute(select(DetectionTask).where(DetectionTask.id == task_id))).scalar_one()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    results = (await db.execute(select(DetectionResult).where(DetectionResult.task_id == task_id))).scalars().all()

    # 将orm对象转换为pydantic
    results_data = [DetectionResultBase.model_validate(result.__dict__) for result in results]

    return DetectionTaskResponse(
        id=task_id,
        original_image_url=task.original_image_url,
        result_image_url=task.result_image_url,
        status=task.status,
        created_at=task.created_at,
        results=results_data
    )

import os
import uuid

from PIL import Image
from sqlalchemy.ext.asyncio import AsyncSession
from ultralytics import YOLO
from app.minio_client import upload_file_to_minio
from app.models.detection import DetectionTask, DetectionResult
from sqlalchemy import select


# 加载模型
model = YOLO("yolo11s.pt")

# 处理检测
async def process_detection(file_path: str, db: AsyncSession):

    # 初始化id
    task_id = str(uuid.uuid4())

    # 保存原始图到 MinIO
    original_url = upload_file_to_minio(file_path, f"original/{task_id}.jpg")

    # 更新任务状态为 processing
    new_task = DetectionTask(id=task_id, original_image_url=original_url, result_image_url="", status="processing")
    db.add(new_task)
    await db.commit()

    try:
        # 执行 YOLO 检测
        results = model(file_path)[0]
        img_with_boxes = results.plot()

        # 保存结果图
        result_img_path = f"/tmp/result_{task_id}.jpg"
        Image.fromarray(img_with_boxes[..., ::-1]).save(result_img_path) # BGR→RGB

        # 上传结果图
        result_url = upload_file_to_minio(result_img_path, f"result/{task_id}.jpg")

        # 保存检测框信息
        detection_results = []
        for box in results.boxes:
            detection_results.append(
                DetectionResult(
                    task_id=task_id,
                    class_name=results.names[int(box.cls.item())],
                    confidence=float(box.conf.item()),
                    x_min=box.xyxy[0][0].item(),
                    y_min=box.xyxy[0][1].item(),
                    x_max=box.xyxy[0][2].item(),
                    y_max=box.xyxy[0][3].item()
                )
            )

        # 更新任务
        stmt = select(DetectionTask).where(DetectionTask.id == task_id)
        task = (await db.execute(stmt)).scalar_one() # db根据stmt执行查询并返回唯一结果
        task.result_image_url = result_url
        task.status = "done"
        db.add_all(detection_results)
        await db.commit()

        # 清理临时文件
        os.remove(file_path)
        os.remove(result_img_path)

        return task_id

    except Exception as e:
        # 失败处理
        stmt = select(DetectionTask).where(DetectionTask.id == task_id)
        task = (await db.execute(stmt)).scalar_one()
        task.status = "failed"
        await db.commit()
        raise e

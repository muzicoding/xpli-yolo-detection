'''
    使用 SQLAlchemy ORM 定义了两个数据库模型
    Model（模型）	  数据库表的映射，用于操作数据库（增删改查）	       数据持久层（ORM 层）
    Schema（模式） 数据结构的契约，用于定义 API 输入/输出的数据格式  接口层（API 层）
'''

from sqlalchemy import Column, String, Text, Float, Enum, DateTime, ForeignKey, Integer
from sqlalchemy.sql import func
from app.database import Base

class DetectionTask(Base):
    __tablename__ = "detection_tasks"

    id = Column(String(36), primary_key=True) # 36位 UUID
    original_image_url = Column(Text, nullable=False) # 原始图片的 URL
    result_image_url = Column(Text, nullable=False) # 处理结果图片的 URL
    status = Column(Enum("pending", "processing", "done", "fail"), default="pending") # 任务状态
    created_at = Column(DateTime(timezone=True), server_default=func.now()) # 创建时间
    updated_at = Column(DateTime(timezone=True), onupdate=func.now()) # 更新时间

class DetectionResult(Base):
    __tablename__ = "detection_results"

    id = Column(Integer, primary_key=True, autoincrement=True) # 自增 ID
    task_id = Column(String(36), ForeignKey("detection_tasks.id", ondelete="CASCADE"), nullable=False) # 关联任务 ID
    class_name = Column(String(50), nullable=False) # 分类名称
    confidence = Column(Float, nullable=False) # 置信度
    x_min = Column(Float, nullable=False) # 边界框
    y_min = Column(Float, nullable=False)
    x_max = Column(Float, nullable=False)
    y_max = Column(Float, nullable=False)

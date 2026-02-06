from datetime import datetime
from typing import List

from pydantic import BaseModel

class DetectionResultBase(BaseModel):
    class_name: str
    confidence: float
    x_min: float
    y_min: float
    x_max: float
    y_max: float

class DetectionTaskResponse(BaseModel):
    id: str
    original_image_url: str
    result_image_url: str
    status: str
    created_at: datetime
    results: List[DetectionResultBase]
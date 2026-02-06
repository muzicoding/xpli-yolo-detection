from minio import Minio
from minio.error import S3Error
from app.config import settings
import uuid
import os

# 创建 MinIO 客户端
minio_client = Minio(
    endpoint=settings.minio_endpoint,
    access_key=settings.minio_access_key,
    secret_key=settings.minio_secret_key,
    secure=settings.minio_secure
)

# 确保 MinIO 存储桶存在
def ensure_bucket():
    if not minio_client.bucket_exists(settings.minio_bucket):
        minio_client.make_bucket(settings.minio_bucket)

def upload_file_to_minio(local_path: str, object_name: str = None) -> str:
    if object_name is None:
        object_name = str(uuid.uuid4()) + "_" + os.path.basename(local_path)
    try:
        minio_client.fput_object(settings.minio_bucket, object_name, local_path)
        url = f"http://{settings.minio_endpoint}/{settings.minio_bucket}/{object_name}"
        return url
    except S3Error as e:
        raise Exception(f"MinIO upload failed: {e}")

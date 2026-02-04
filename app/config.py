import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # MySql
    mysql_host: str
    mysql_port: int
    mysql_user: str
    mysql_password: str
    mysql_db: str

    # MinIO
    minio_endpoint: str
    minio_access_key: str
    minio_secret_key: str
    minio_bucket: str
    minio_secure: bool

    # Pydantic优先从项目根目录下的 .env 文件中读取这些配置。
    class Config:
        env_file = ".env"

settings = Settings()
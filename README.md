# 基于FastAPI的YOLO目标检测项目

## 安装依赖
```bash
pip install -r requirements.txt
```

## 配置
`config.py`中配置MinIO和数据库信息

## 项目结构
```text
yolo-detection/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI 入口
│   ├── config.py               # 配置文件（MinIO / DB）
│   ├── models/                 # 数据库模型（SQLAlchemy）
│   │   └── detection.py
│   ├── schemas/                # Pydantic 模型（请求/响应）
│   │   └── detection.py
│   ├── database.py             # 异步数据库连接
│   ├── minio_client.py         # MinIO 客户端封装
│   ├── services/
│   │   └── detection_service.py # 核心检测逻辑
│   └── api/
│       └── v1/
│           └── detection.py    # 路由接口
├── requirements.txt
└── README.md
```
## 接口
### 上传图片并检测
```bash
curl -X POST http://localhost:8000/api/v1/detection/upload \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test.jpg"
```

### 获取检测结果
```bash
curl http://localhost:8000/api/v1/detection/a1b2c3...
```


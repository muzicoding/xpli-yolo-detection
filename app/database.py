'''
    `create_async_engine`：用于创建一个异步数据库引擎，支持 `async/await`。
    `AsyncSession`：异步会话类，用于执行数据库操作（如查询、插入等），必须在 `async with` 中使用。
    `declarative_base()`：返回一个基类，所有你的数据库模型（表）都要继承它。
'''
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base
from app.config import settings

# SQLAlchemy 的数据库连接字符串 dialect+driver://user:password@host:port/database
# `mysql`：数据库类型。 `aiomysql`：异步驱动（基于 asyncio 的 MySQL 驱动）
DATABASE_URL = (f"mysql+aiomysql://{settings.mysql_user}:{settings.mysql_password}"
                f"@{settings.mysql_host}:{settings.mysql_port}/{settings.mysql_db}")
print(DATABASE_URL)

# `create_async_engine(...)`：创建一个全局的异步数据库引擎。
# `echo=True`：开启 SQL 日志，所有执行的 SQL 语句会打印到控制台（开发时很有用，生产环境应设为 False）。
engine = create_async_engine(DATABASE_URL, echo=True)
# 所有 ORM 模型（比如 User, DetectionResult 等）都要继承 Base。
Base = declarative_base()

# 数据库会话依赖
async def get_db():
    async with AsyncSession(engine) as session:
        yield session

'''
    1. 当某个 API 路由需要数据库会话时，调用 `get_db()`。
    2. `async with AsyncSession(engine) as session`：
        - 自动创建一个 AsyncSession 实例。
        - 使用完后（即使发生异常），自动关闭会话并释放连接回连接池。
    3. `yield session`：
        - 将 `session` 对象“交给”调用者（比如一个路由函数）。
        - 路由函数执行完后，程序会回到这里继续执行（完成上下文管理器的清理）。
'''
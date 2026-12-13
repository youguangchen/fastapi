# 数据库会话层：负责创建引擎和会话工厂，供路由层获取数据库会话
# 链路位置：config.py(db_url) → 本文件(engine/SessionLocal) → 路由 Depends(get_db)

from sqlalchemy import create_engine  # create_engine 在 sqlalchemy 顶层，不在 sqlalchemy.orm
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

# 创建数据库引擎：它是连接池 + 数据库驱动的封装，整个程序只创建一个（全局复用）
engine = create_engine(
    settings.db_url,  # 连接串来自配置类；原代码写成 database_uri 是错的
    pool_pre_ping=True,  # 每次取连接前先探活，避免使用已断开的连接
    pool_recycle=3600,  # 连接存活 3600 秒后回收，防止 MySQL 8 小时超时断连
    echo=False,  # 是否打印 SQL 语句，调试时改 True
)

# 会话工厂：调用 SessionLocal() 就产出一个新的数据库会话（=一次数据库操作的上下文）
# autoflush=False：不自动刷新，等 commit 时统一提交，性能更好、更可控
# autocommit=False：不自动提交，必须显式 commit，事务更安全
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """依赖注入函数：FastAPI 路由通过 Depends(get_db) 自动拿到会话。

    yield 之前：创建会话交给路由用；
    yield 之后：路由结束后自动关闭会话，无论成功还是异常都不会泄漏连接。
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

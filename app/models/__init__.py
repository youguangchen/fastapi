# 模型包的统一出口
# 关键点：必须先定义 Base，再导入 User —— 顺序反了会造成循环导入
# 因为 user.py 里写了 from app.models import Base，它要等这里的 Base 创建好才能拿到

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """所有 ORM 模型的公共基类：SQLAlchemy 2.0 声明式写法。

    User 等模型继承它后，SQLAlchemy 会自动把字段映射成数据库表结构。
    """


# Base 定义完成后再导入 User，确保 user.py 能顺利拿到 Base
from app.models.user import User  # noqa: E402  （注释：此导入必须放在 Base 之后）

# __all__ 控制 from app.models import * 时导出哪些名字
__all__ = ["Base", "User"]

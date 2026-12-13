"""用户模型 user：ORM 层，和数据库里的 user 表一一对应。

SQLAlchemy 2.0 声明式写法：
    - class User(Base)：继承基类，表示这是一张表
    - Mapped[类型]：字段的 Python 类型注解
    - mapped_column(...)：字段映射到数据库列的具体规则
"""

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base  # 公共基类，由 models/__init__.py 提供


class User(Base):
    """用户对象：对应数据库的 user 表。"""

    __tablename__ = "user"  # 表名

    # 用户ID：BigInteger 类型、自增主键
    # primary_key=True 设为主键；autoincrement=True 让数据库自动递增赋值
    user_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True, comment="用户ID"
    )

    # 用户名：最长 50 字符，不允许为空
    # 第一个位置参数 "user_name" 是数据库里的真实列名；
    # Python 属性仍叫 username，Schema 层通过 alias 对外输出 userName，三层命名互不影响
    username: Mapped[str] = mapped_column(
        "user_name", String(50), nullable=False, comment="用户名"
    )

    # 性别：可为空（0=男，1=女）
    # Mapped[int | None] 里的 | None 表示这个字段允许存 NULL
    sex: Mapped[int | None] = mapped_column(
        Integer, nullable=True, comment="用户性别(0男1女)"
    )

    # 头像：可为空，存图片 URL，最长 255 字符
    avatar: Mapped[str | None] = mapped_column(
        String(255), nullable=True, comment="用户头像"
    )

    # 密码：不允许为空，存的是 bcrypt 加密后的哈希串（不是明文！）
    # 长度给 255 是为了容纳 bcrypt 哈希（60 字符）和未来可能的算法升级
    password: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="密码"
    )

    # 创建时间：数据库里是 NOT NULL，默认值由数据库生成（当前时间戳）
    # server_default=func.current_timestamp() 表示默认值在数据库端计算
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="创建时间",
    )

"""首页路由：所有对外接口都放在 routers 包里，再由 main.py 统一挂载。

一个 @router.xxx 装饰器 = 一个接口。
本文件演示两个接口：首页、以及查询数据库的测试接口。
"""

from fastapi import APIRouter, Depends  # Depends：声明"依赖注入"，自动帮路由准备参数
from sqlalchemy import select  # select：SQLAlchemy 2.0 的查询语句构造器
from sqlalchemy.orm import Session  # Session：数据库会话的类型（用于参数注解）

from app.core.logger import logger  # 项目统一日志对象（loguru）
from app.db.session import get_db  # 依赖函数：产出数据库会话并负责关闭
from app.models import User  # ORM 模型，对应 user 表
from app.schemas.common import ajax_success  # 统一成功响应格式
from app.schemas.user import UserSchema  # 响应 Schema：ORM 对象 → 前端 JSON

router = APIRouter()  # 路由集合，main.py 里 include_router 把它挂到 app 上


@router.get("/", summary="后端首页")
def home():
    """接口1：访问根路径，返回简单的健康检查信息。"""
    logger.info("有人访问了后端")
    return {"Hello": "World"}


@router.get("/testDb", summary="测试数据库查询")
def test_db(db: Session = Depends(get_db)):
    """接口2：演示完整链路——拿会话 → 查库 → 用 Schema 格式化 → 统一响应。

    db: Session = Depends(get_db) 的含义：
        FastAPI 看到 Depends(get_db)，会先调用 get_db 拿到会话，
        再把它作为参数 db 传进来；请求结束后自动关闭会话。
    """
    # 查询 user 表的所有记录：select(User) 生成 SQL，execute 执行，scalars().all() 取成对象列表
    users = db.execute(select(User)).scalars().all()

    # 把 ORM 对象转成前端要的字典列表
    # 用列表推导式 [ ... for u in users ]；原代码写成 {u.username} 是集合(set)，
    # 既不是字典也无法被 JSON 序列化，会报错
    # exclude={"password"}：密码哈希属于敏感信息，绝不能返回给前端
    data = [
        UserSchema.model_validate(u).model_dump(by_alias=True, exclude={"password"})
        for u in users
    ]

    return ajax_success(data=data)

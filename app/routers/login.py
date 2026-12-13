"""登录路由：校验用户名密码，成功后签发 JWT 令牌返回前端。

职责链路：请求体(LoginBody) → 查库(user_service) → 校验密码(security_utils)
          → 签发 token(token_service) → 统一响应(ajax_success)
失败路径：raise ServiceError → 全局异常处理器 → ajax_error 格式响应

这是"取长补短"后的理想版：
    - 用 POST（凭据放请求体，不用 GET）
    - 所有失败分支用 raise（不是 return），才能触发全局异常处理器
    - 用 service 返回的真实键名 userId/userName（不是 id/username）
    - 用 .get() 安全取值（键缺失返回 None，不抛 KeyError）
    - 签进 token 的信息剔除 password（JWT 载荷对客户端可见）
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session  # 会话类型注解用 ORM 的 Session，不是 session 模块

from app.core import token_service
from app.core.exception_handler import ServiceError
from app.db import session  # session.get_db 是依赖注入函数
from app.schemas.common import ajax_success
from app.schemas.login import LoginBody
from app.service import user_service
from app.utils.security_utils import matches_password

router = APIRouter()


@router.post("/login")
def login(body: LoginBody, db: Session = Depends(session.get_db)):
    """用户登录接口。

    参数：
        body: 登录请求体，含 username / password，由 Pydantic 自动校验
        db:   数据库会话，由 Depends(session.get_db) 注入（注意 get_db 后不写括号）

    返回：
        成功：ajax_success(data={"token": ...})
        失败：抛 ServiceError，由全局异常处理器转成 {code:500, msg:...}
    """
    # 1. 清洗输入：去首尾空格，避免误输入空白导致查不到用户
    username = (body.username or "").strip()
    password = (body.password or "").strip()

    # 2. 参数校验：用 or 而非 and —— 用户名、密码任一为空都要拦截
    #    原代码写 not(username or password)，只有两个都空才拦，漏掉单个为空的情况
    if not username or not password:
        raise ServiceError("用户名或者密码为空")

    # 3. 查库：service 返回的字典键是驼峰（userId/userName/sex/avatar/password...）
    user = user_service.select_user_by_user_name(db, username)
    if not user:
        raise ServiceError("用户名错误")

    # 4. 校验密码：拿用户输入的明文和库里的 bcrypt 哈希比对
    #    password 字段来自 service 返回的字典（内含哈希），这是内部校验用，不对外
    if not matches_password(password, user.get("password") or ""):
        raise ServiceError("密码错误")

    # 5. 组装签进 token 的用户信息
    #    只用 .get() 取 service 返回的真实键名（userId/userName）；
    #    关键是不要放 password —— create_token 会把整个字典签进 JWT，
    #    而 JWT 载荷只是 Base64 编码，客户端无需密钥就能解开看到内容
    login_user = {
        "userId": user.get("userId"),
        "user": {
            "userId": user.get("userId"),
            "userName": user.get("userName"),
            "sex": user.get("sex"),
            "avatar": user.get("avatar"),
            # 注意：这里刻意不含 password
        },
    }

    # 6. 签发 token：create_token 内部会补上 loginTime / expireTime 再签名
    token = token_service.create_token(login_user)

    # 7. 统一成功响应：token 嵌在 data 里，前端读 res.data.token
    return ajax_success(data={"token": token})

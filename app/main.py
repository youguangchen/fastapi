"""FastAPI 应用入口：整个后端的组装中心。

启动方式：uvicorn app.main:app --reload
职责：创建 app → 配置中间件 → 挂载路由 → 挂载静态资源。
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.exception_handler import register_exception_handlers
from app.core.logger import logger  # noqa: F401  （保留导入，供后续接口打日志用）
from app.routers import index, login

# 创建 FastAPI 实例：整个后端应用对象，uvicorn 启动的就是它
# docs_url / redoc_url 指定接口文档地址：/docs 和 /redoc
app = FastAPI(
    title="My First API",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ---- 跨域配置（CORS）----
# 浏览器安全策略默认阻止不同源（协议/域名/端口不同）的请求。
# 这段配置告诉浏览器："允许外部网站访问我"，前端才能从别的域名调这个后端。
app.add_middleware(
    CORSMiddleware,
    # 1. 允许哪些来源访问：用正则 .* 表示允许所有来源
    #    注意：要配合下面的 allow_credentials=True，必须用正则方式；
    #    若写成 allow_origins=["*"] 会和携带凭证冲突而不生效
    allow_origin_regex=".*",
    # 2. 允许携带凭证（如 cookies、HTTP 认证信息）
    allow_credentials=True,
    # 3. 允许的 HTTP 方法：* 表示 GET/POST/PUT/DELETE 全都允许
    allow_methods=["*"],
    # 4. 允许携带的请求头：* 表示全部允许
    allow_headers=["*"],
    # 5. 预检请求缓存时间（秒）：复杂请求前浏览器会先发 OPTIONS 预检，
    #    1800 秒内同一来源不用重复发，减少请求次数
    max_age=1800,
)

# ---- 注册路由 ----
# 把 routers/index.py 里的接口挂到 app 上，访问 / 才能命中 home()
# 以后新增路由文件，照这样加一行 include_router 即可
app.include_router(index.router)
# 登录路由：POST /login，校验用户名密码后签发 token
app.include_router(login.router)

# ---- 注册全局异常处理器 ----
# 路由里抛出 ServiceError 时，由 exception_handler 统一转成 ajax_error 格式响应
register_exception_handlers(app)

# ---- 静态资源挂载 ----
# 把本地 file 目录映射到 URL 的 /profile 路径：
# 比如 file/img.png 可以通过 http://域名/profile/img.png 访问
profile_dir = Path(settings.fast_profile)
profile_dir.mkdir(parents=True, exist_ok=True)  # 目录不存在就创建，exist_ok 避免重复创建报错
app.mount("/profile", StaticFiles(directory=profile_dir), name="profile")

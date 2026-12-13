"""全局异常处理器：把业务异常统一转成前端能看懂的响应格式。

作用：
    路由里只要 raise ServiceError("错误信息")，不用每个接口都 try/except，
    这里会自动接住，按 ajax_error 的格式返回，前端拿到统一的 {code, msg}。

接线方式：
    在 main.py 里调用 register_exception_handlers(app)，把处理器注册到应用上。
"""

from fastapi import FastAPI, Request
from starlette.responses import JSONResponse

from app.core.logger import logger  # 直接从模块导入日志对象（不是 from app.core import logger）
from app.schemas.common import ajax_error


class ServiceError(Exception):
    """业务异常：路由里主动抛出，表示"业务上失败了"（如用户不存在、密码错误）。

    和 HTTP 状态码无关 —— 这里按项目约定，仍然返回 HTTP 200，
    但响应体里 code=500、msg=错误信息，由前端根据 code 判断成败。
    """

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)  # 调用父类构造，便于日志/调试时显示完整异常信息


def register_exception_handlers(app: FastAPI) -> None:
    """把 ServiceError 处理器注册到 app 上（注意是函数，不是 class）。

    原代码写成 `class register_exception_handlers(app: FastAPI):` —— 类定义
    后面不能跟参数，这是语法错误，模块根本无法加载。注册处理器是"执行一个动作"，
    应该用函数，在 main.py 里调用 register_exception_handlers(app)。
    """

    @app.exception_handler(ServiceError)
    async def service_error_handler(request: Request, exc: ServiceError):
        """当任意路由抛出 ServiceError 时，FastAPI 自动调用这个函数生成响应。

        参数：
            request: 触发异常的请求对象（这里没用到，但处理器签名要求有）
            exc:     抛出的 ServiceError 实例，通过 exc.message 拿到错误信息
        返回：
            JSONResponse：HTTP 200 + ajax_error 格式的响应体
        """
        logger.info(f"系统异常: {exc.message}")
        # 用 JSONResponse 而不是直接 return dict，是为了明确指定 HTTP 状态码
        # 项目约定业务失败仍用 HTTP 200，靠响应体里的 code 区分
        return JSONResponse(status_code=200, content=ajax_error(exc.message))

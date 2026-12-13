"""登录/注册请求体 Schema：规定这两个接口接收什么参数、做什么校验。

请求体（Request Body）：和响应体相反，是前端 POST 过来的 JSON 数据。
Pydantic 会自动校验：类型对不对、长度够不够、数字范围合不合法。
"""

from pydantic import BaseModel, Field


class LoginBody(BaseModel):
    """登录请求体：用户名 + 密码。

    model_config 的 populate_by_name=True：字段名和别名同名，允许两种写法传值。
    username 允许为空（default=None），是因为历史数据可能没有用户名；
    password 必填，没传的话 Pydantic 直接返回 422。
    """

    model_config = {"populate_by_name": True}

    username: str | None = Field(default=None, alias="username")
    password: str


class RegisterBody(BaseModel):
    """注册请求体：在登录基础上增加了长度和范围校验。

    类名按 PEP8 规范用大驼峰 RegisterBody（原来是 registerBody）。
    """

    model_config = {"populate_by_name": True}

    username: str = Field(alias="username")
    # 密码 6~20 位：min_length / max_length 由 Pydantic 自动校验
    password: str = Field(min_length=6, max_length=20, alias="password")
    # 年龄 1~20：default=19 是缺省值，ge/le 是大于等于/小于等于
    age: int = Field(default=19, ge=1, le=20, alias="age")
